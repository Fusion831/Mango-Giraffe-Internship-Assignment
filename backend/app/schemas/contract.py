import uuid
from datetime import datetime
from pydantic import BaseModel


class ContractUploadResponse(BaseModel):
    """Response model for the /api/upload-contract endpoint, hiding DB internals."""

    id: uuid.UUID
    document_id: str
    signature_request_id: str
    signer_url: str | None = None
    status: str
    created_at: datetime
    updated_at: datetime


class SignatureStatusResponse(BaseModel):
    """Response model for the /api/signature-status endpoint, returned to the frontend."""

    signatureRequestId: str
    documentId: str
    status: str
    signerStatus: str | None = None
    signerUrl: str | None = None
    signedAt: datetime | None = None
