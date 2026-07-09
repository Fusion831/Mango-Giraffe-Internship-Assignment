from datetime import datetime
from pydantic import BaseModel


class UploadDocumentResponse(BaseModel):
    """Response schema for the document upload endpoint."""

    documentType: str
    id: str
    name: str
    validUpto: datetime
    traceId: str


class SignatureConfig(BaseModel):
    """Configuration for signature rendering on the PDF."""

    height: int
    width: int
    position: str
    onPages: list[str]


class SignerRequest(BaseModel):
    """Request model for individual signer details."""

    identifier: str
    displayName: str
    birthYear: str | None = None
    signature: SignatureConfig


class CreateSignatureRequest(BaseModel):
    """Request body for creating a signature session."""

    documentId: str
    redirectUrl: str
    signers: list[SignerRequest]


class SignatureDetails(BaseModel):
    """Aadhaar verification details populated after successful signing."""

    aadhaarName: str
    aadhaarSuffix: str
    birthYear: str
    gender: str
    postalCode: str
    timeStamp: datetime
    photoHash: str | None = None


class SignerResponse(BaseModel):
    """Response model for individual signer status returned by Setu API."""

    id: str
    identifier: str
    displayName: str
    birthYear: str | None = None
    status: str
    url: str | None = None
    errCode: str | None = None
    location: str | None = None
    signatureDetails: SignatureDetails | None = None


class SignatureRequestResponse(BaseModel):
    """Consolidated response schema for signature creation and status checking."""

    id: str
    documentId: str | None = None
    redirectUrl: str | None = None
    status: str
    traceId: str | None = None
    signers: list[SignerResponse]


class GetDownloadUrlResponse(BaseModel):
    """Response schema for the download signed document URL endpoint."""

    downloadUrl: str
    id: str
    validUpto: datetime
    traceId: str
