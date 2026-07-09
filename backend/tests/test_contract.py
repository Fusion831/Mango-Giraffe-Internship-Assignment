import uuid
from datetime import datetime, timezone
from unittest.mock import AsyncMock, patch

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.schemas.setu import (
    SignatureRequestResponse,
    SignerResponse,
    UploadDocumentResponse,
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
