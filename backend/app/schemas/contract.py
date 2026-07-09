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
