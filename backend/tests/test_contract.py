import uuid
import httpx
from datetime import datetime, timezone
from unittest.mock import AsyncMock, patch

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.schemas.setu import (
    SignatureRequestResponse,
    SignerResponse,
    UploadDocumentResponse,
    GetDownloadUrlResponse,
)


@pytest.fixture
def mock_setu_client():
    """Fixture to mock the singleton setu_client imported in upload service."""
    with patch("app.services.upload.setu_client") as mock:
        yield mock


@pytest.fixture
def mock_status_setu_client():
    """Fixture to mock the singleton setu_client imported in status service."""
    with patch("app.services.status.setu_client") as mock:
        yield mock


@pytest.fixture
def mock_download_setu_client():
    """Fixture to mock the singleton setu_client imported in download service."""
    with patch("app.services.download.setu_client") as mock:
        yield mock


def test_upload_contract_success(mock_setu_client):
    """Test successful contract upload, Setu integration, database persistence, and clean response model."""
    sig_req_id = f"mock-sig-req-{uuid.uuid4()}"

    mock_setu_client.upload_document = AsyncMock(
        return_value=UploadDocumentResponse(
            documentType="application/pdf",
            id="mock-doc-123",
            name="test_contract.pdf",
            validUpto=datetime.now(timezone.utc),
            traceId="trace-upload-123",
        )
    )

    mock_setu_client.create_signature = AsyncMock(
        return_value=SignatureRequestResponse(
            id=sig_req_id,
            documentId="mock-doc-123",
            redirectUrl="https://example.com/callback",
            status="sign_initiated",
            traceId="trace-sig-456",
            signers=[
                SignerResponse(
                    id="mock-signer-789",
                    identifier="9876543210",
                    displayName="Ian Fernandes",
                    status="pending",
                    url=f"https://dg-sandbox.setu.co/signature/preview?id={sig_req_id}",
                )
            ],
        )
    )
    with TestClient(app) as client:
        files = {"document": ("test_contract.pdf", b"%PDF-1.4 mock", "application/pdf")}
        data = {
            "signer_identifier": "9876543210",
            "signer_display_name": "Ian Fernandes",
            "redirect_url": "https://example.com/callback",
        }

        response = client.post("/api/upload-contract", files=files, data=data)
        assert response.status_code == 200
        response_data = response.json()

        assert "id" in response_data
        assert response_data["document_id"] == "mock-doc-123"
        assert response_data["signature_request_id"] == sig_req_id
        assert (
            response_data["signer_url"]
            == f"https://dg-sandbox.setu.co/signature/preview?id={sig_req_id}"
        )
        assert response_data["status"] == "sign_initiated"
        assert "created_at" in response_data
        assert "updated_at" in response_data


def test_upload_contract_invalid_file_format():
    """Test validation failing when a non-PDF file is uploaded."""
    with TestClient(app) as client:
        files = {"document": ("test_contract.txt", b"plain text", "text/plain")}
        data = {
            "signer_identifier": "9876543210",
            "signer_display_name": "Ian Fernandes",
            "redirect_url": "https://example.com/callback",
        }

        response = client.post("/api/upload-contract", files=files, data=data)

        assert response.status_code == 400
        assert "Only PDF files are allowed" in response.json()["detail"]


def test_get_signature_status_success(mock_setu_client, mock_status_setu_client):
    """Test retrieving signature status, synchronizing the status in DB, and querying via Setu request ID."""
    sig_req_id = f"mock-sig-req-status-{uuid.uuid4()}"

    # Mock upload client calls for seeding
    mock_setu_client.upload_document = AsyncMock(
        return_value=UploadDocumentResponse(
            documentType="application/pdf",
            id="mock-doc-123",
            name="test_contract.pdf",
            validUpto=datetime.now(timezone.utc),
            traceId="trace-upload-123",
        )
    )
    mock_setu_client.create_signature = AsyncMock(
        return_value=SignatureRequestResponse(
            id=sig_req_id,
            documentId="mock-doc-123",
            redirectUrl="https://example.com/callback",
            status="sign_initiated",
            traceId="trace-sig-456",
            signers=[
                SignerResponse(
                    id="mock-signer-789",
                    identifier="9876543210",
                    displayName="Ian Fernandes",
                    status="pending",
                    url=f"https://dg-sandbox.setu.co/signature/preview?id={sig_req_id}",
                )
            ],
        )
    )

    # Mock status client response showing updated status 'sign_completed'
    mock_status_setu_client.get_signature_status = AsyncMock(
        return_value=SignatureRequestResponse(
            id=sig_req_id,
            documentId="mock-doc-123",
            redirectUrl="https://example.com/callback",
            status="sign_completed",
            traceId="trace-sig-456",
            signers=[
                SignerResponse(
                    id="mock-signer-789",
                    identifier="9876543210",
                    displayName="Ian Fernandes",
                    status="signed",
                    url=None,
                )
            ],
        )
    )

    with TestClient(app) as client:
        # Seed signature request database entry via API
        files = {"document": ("test_contract.pdf", b"%PDF-1.4 mock", "application/pdf")}
        data = {
            "signer_identifier": "9876543210",
            "signer_display_name": "Ian Fernandes",
            "redirect_url": "https://example.com/callback",
        }
        upload_resp = client.post("/api/upload-contract", files=files, data=data)
        assert upload_resp.status_code == 200

        # Call signature-status using Setu signature request ID
        status_resp = client.get(f"/api/signature-status/{sig_req_id}")
        assert status_resp.status_code == 200
        status_data = status_resp.json()
        assert status_data["signatureRequestId"] == sig_req_id
        assert status_data["status"] == "sign_completed"
        assert status_data["signerStatus"] == "signed"
        assert status_data["signerUrl"] is None


def test_get_signature_status_not_found():
    """Test retrieving status for a non-existent signature request returns 404."""
    with TestClient(app) as client:
        response = client.get("/api/signature-status/non-existent-id")
        assert response.status_code == 404
        assert "not found in the database" in response.json()["detail"]


def test_download_contract_success(
    mock_setu_client, mock_status_setu_client, mock_download_setu_client
):
    """Test successful document download proxying once signature is marked complete."""
    sig_req_id = f"mock-sig-req-dl-{uuid.uuid4()}"

    # 1. Mock upload & status to seed a completed signature request
    mock_setu_client.upload_document = AsyncMock(
        return_value=UploadDocumentResponse(
            documentType="application/pdf",
            id="mock-doc-123",
            name="test_contract.pdf",
            validUpto=datetime.now(timezone.utc),
            traceId="trace-upload-123",
        )
    )
    mock_setu_client.create_signature = AsyncMock(
        return_value=SignatureRequestResponse(
            id=sig_req_id,
            documentId="mock-doc-123",
            redirectUrl="https://example.com/callback",
            status="sign_initiated",
            traceId="trace-sig-456",
            signers=[
                SignerResponse(
                    id="mock-signer-789",
                    identifier="9876543210",
                    displayName="Ian Fernandes",
                    status="pending",
                    url="https://example.com",
                )
            ],
        )
    )
    mock_status_setu_client.get_signature_status = AsyncMock(
        return_value=SignatureRequestResponse(
            id=sig_req_id,
            documentId="mock-doc-123",
            status="sign_completed",
            signers=[
                SignerResponse(
                    id="mock-signer-789",
                    identifier="9876543210",
                    displayName="Ian Fernandes",
                    status="signed",
                )
            ],
        )
    )

    # 2. Mock download client & S3 call
    mock_download_setu_client.get_signature_status = AsyncMock(
        return_value=SignatureRequestResponse(
            id=sig_req_id,
            documentId="mock-doc-123",
            status="sign_completed",
            signers=[
                SignerResponse(
                    id="mock-signer-789",
                    identifier="9876543210",
                    displayName="Ian Fernandes",
                    status="signed",
                )
            ],
        )
    )
    mock_download_setu_client.get_download_url = AsyncMock(
        return_value=GetDownloadUrlResponse(
            downloadUrl="https://s3.amazonaws.com/mock-bucket/signed.pdf",
            id=sig_req_id,
            validUpto=datetime.now(timezone.utc),
            traceId="trace-dl-url-123",
        )
    )

    mock_pdf_content = b"%PDF mock signed document content"
    with TestClient(app) as client:
        # Seed record
        files = {"document": ("test_contract.pdf", b"%PDF-1.4 mock", "application/pdf")}
        data = {
            "signer_identifier": "9876543210",
            "signer_display_name": "Ian Fernandes",
            "redirect_url": "https://example.com/callback",
        }
        upload_resp = client.post("/api/upload-contract", files=files, data=data)
        assert upload_resp.status_code == 200

        # Update to completed
        status_resp = client.get(f"/api/signature-status/{sig_req_id}")
        assert status_resp.status_code == 200

        # Download the document (mocking S3 GET)
        with patch("httpx.AsyncClient.get", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = httpx.Response(
                status_code=200,
                content=mock_pdf_content,
                request=httpx.Request(
                    "GET", "https://s3.amazonaws.com/mock-bucket/signed.pdf"
                ),
            )

            dl_resp = client.get(f"/api/download/{sig_req_id}")
            assert dl_resp.status_code == 200
            assert dl_resp.content == mock_pdf_content
            assert dl_resp.headers["Content-Type"] == "application/pdf"
            assert (
                f'attachment; filename="signed_{sig_req_id}.pdf"'
                in dl_resp.headers["Content-Disposition"]
            )


def test_download_contract_not_complete(mock_setu_client, mock_download_setu_client):
    """Test downloading a contract that is not signed returns a 400 Bad Request."""
    sig_req_id = f"mock-sig-req-dl-fail-{uuid.uuid4()}"

    mock_setu_client.upload_document = AsyncMock(
        return_value=UploadDocumentResponse(
            documentType="application/pdf",
            id="mock-doc-123",
            name="test_contract.pdf",
            validUpto=datetime.now(timezone.utc),
            traceId="trace-upload-123",
        )
    )
    mock_setu_client.create_signature = AsyncMock(
        return_value=SignatureRequestResponse(
            id=sig_req_id,
            documentId="mock-doc-123",
            redirectUrl="https://example.com/callback",
            status="sign_initiated",
            traceId="trace-sig-456",
            signers=[
                SignerResponse(
                    id="mock-signer-789",
                    identifier="9876543210",
                    displayName="Ian Fernandes",
                    status="pending",
                    url="https://example.com",
                )
            ],
        )
    )

    mock_download_setu_client.get_signature_status = AsyncMock(
        return_value=SignatureRequestResponse(
            id=sig_req_id,
            documentId="mock-doc-123",
            status="sign_initiated",
            signers=[
                SignerResponse(
                    id="mock-signer-789",
                    identifier="9876543210",
                    displayName="Ian Fernandes",
                    status="pending",
                )
            ],
        )
    )

    with TestClient(app) as client:
        # Seed record (status defaults to sign_initiated)
        files = {"document": ("test_contract.pdf", b"%PDF-1.4 mock", "application/pdf")}
        data = {
            "signer_identifier": "9876543210",
            "signer_display_name": "Ian Fernandes",
            "redirect_url": "https://example.com/callback",
        }
        upload_resp = client.post("/api/upload-contract", files=files, data=data)
        assert upload_resp.status_code == 200

        # Attempt download directly
        dl_resp = client.get(f"/api/download/{sig_req_id}")
        assert dl_resp.status_code == 400
        assert "Only signed documents can be downloaded" in dl_resp.json()["detail"]


def test_download_contract_unknown_request():
    """Test downloading a non-existent signature request returns 404."""
    with TestClient(app) as client:
        response = client.get("/api/download/non-existent-id")
        assert response.status_code == 404
        assert "not found in the database" in response.json()["detail"]


def test_download_contract_failed_setu_download(
    mock_setu_client, mock_status_setu_client, mock_download_setu_client
):
    """Test graceful handling when S3 download fails."""
    sig_req_id = f"mock-sig-req-dl-fail-{uuid.uuid4()}"

    mock_setu_client.upload_document = AsyncMock(
        return_value=UploadDocumentResponse(
            documentType="application/pdf",
            id="mock-doc-123",
            name="test_contract.pdf",
            validUpto=datetime.now(timezone.utc),
            traceId="trace-upload-123",
        )
    )
    mock_setu_client.create_signature = AsyncMock(
        return_value=SignatureRequestResponse(
            id=sig_req_id,
            documentId="mock-doc-123",
            redirectUrl="https://example.com/callback",
            status="sign_initiated",
            traceId="trace-sig-456",
            signers=[
                SignerResponse(
                    id="mock-signer-789",
                    identifier="9876543210",
                    displayName="Ian Fernandes",
                    status="pending",
                    url="https://example.com",
                )
            ],
        )
    )
    mock_status_setu_client.get_signature_status = AsyncMock(
        return_value=SignatureRequestResponse(
            id=sig_req_id,
            documentId="mock-doc-123",
            status="sign_completed",
            signers=[
                SignerResponse(
                    id="mock-signer-789",
                    identifier="9876543210",
                    displayName="Ian Fernandes",
                    status="signed",
                )
            ],
        )
    )

    mock_download_setu_client.get_signature_status = AsyncMock(
        return_value=SignatureRequestResponse(
            id=sig_req_id,
            documentId="mock-doc-123",
            status="sign_completed",
            signers=[
                SignerResponse(
                    id="mock-signer-789",
                    identifier="9876543210",
                    displayName="Ian Fernandes",
                    status="signed",
                )
            ],
        )
    )
    mock_download_setu_client.get_download_url = AsyncMock(
        return_value=GetDownloadUrlResponse(
            downloadUrl="https://s3.amazonaws.com/mock-bucket/signed.pdf",
            id=sig_req_id,
            validUpto=datetime.now(timezone.utc),
            traceId="trace-dl-url-123",
        )
    )

    with TestClient(app) as client:
        # Seed record
        files = {"document": ("test_contract.pdf", b"%PDF-1.4 mock", "application/pdf")}
        data = {
            "signer_identifier": "9876543210",
            "signer_display_name": "Ian Fernandes",
            "redirect_url": "https://example.com/callback",
        }
        upload_resp = client.post("/api/upload-contract", files=files, data=data)
        assert upload_resp.status_code == 200

        # Update status
        status_resp = client.get(f"/api/signature-status/{sig_req_id}")
        assert status_resp.status_code == 200

        # Mock S3 response throwing 500 error
        with patch("httpx.AsyncClient.get", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = httpx.Response(
                status_code=500,
                request=httpx.Request(
                    "GET", "https://s3.amazonaws.com/mock-bucket/signed.pdf"
                ),
            )

            dl_resp = client.get(f"/api/download/{sig_req_id}")
            assert dl_resp.status_code == 502
            assert "Failed to download signed document" in dl_resp.json()["detail"]
