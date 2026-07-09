from pydantic import BaseModel


class UploadDocumentResponse(BaseModel):
    """Response schema for the document upload endpoint."""

    documentType: str
    id: str
    name: str
    validUpto: str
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
    timeStamp: str


class SignerResponse(BaseModel):
    """Response model for individual signer status."""

    status: str
    url: str | None = None
    signatureDetails: SignatureDetails | None = None


class CreateSignatureResponse(BaseModel):
    """Response schema for the create signature request endpoint."""

    documentId: str
    id: str
    redirectUrl: str
    status: str
    traceId: str
    signers: list[SignerResponse]


class GetSignatureStatusResponse(BaseModel):
    """Response schema for fetching the status of a signature request."""

    status: str
    signers: list[SignerResponse]


class GetDownloadUrlResponse(BaseModel):
    """Response schema for the download signed document URL endpoint."""

    downloadUrl: str
    id: str
    validUpto: str
    traceId: str
