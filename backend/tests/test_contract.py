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


def test_upload_contract_success(mock_setu_client):
    """Test successful contract upload, Setu integration, database persistence, and clean response model."""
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
            id="mock-sig-req-456",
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
                    url="https://dg-sandbox.setu.co/signature/preview?id=mock-sig-req-456",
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
        assert response_data["signature_request_id"] == "mock-sig-req-456"
        assert (
            response_data["signer_url"]
            == "https://dg-sandbox.setu.co/signature/preview?id=mock-sig-req-456"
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
