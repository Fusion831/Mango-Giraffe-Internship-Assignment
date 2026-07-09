import httpx

from app.core.config import settings
from app.schemas.setu import (
    CreateSignatureRequest,
    CreateSignatureResponse,
    GetDownloadUrlResponse,
    GetSignatureStatusResponse,
    UploadDocumentResponse,
)


class SetuClientError(Exception):
    """Custom exception raised when Setu API calls fail."""

    def __init__(
        self,
        message: str,
        status_code: int | None = None,
        response_body: str | None = None,
    ):
        super().__init__(message)
        self.status_code = status_code
        self.response_body = response_body


class SetuClient:
    """Client for interacting with the Setu Aadhaar eSign Sandbox APIs."""

    def __init__(self):
        self.base_url = settings.SETU_BASE_URL
        self.headers = settings.setu_headers

    def _handle_response(self, response: httpx.Response) -> dict:
        """Helper to validate the response and parse JSON."""
        try:
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            raise SetuClientError(
                message=f"Setu API error {response.status_code}: {response.reason_phrase}",
                status_code=response.status_code,
                response_body=response.text,
            ) from e
        except Exception as e:
            raise SetuClientError(
                message=f"Failed to parse Setu API response: {e}",
                status_code=response.status_code,
                response_body=response.text,
            ) from e

    async def upload_document(
        self, document: bytes, name: str, password: str | None = None
    ) -> UploadDocumentResponse:
        """Uploads a PDF document to Setu and returns the document metadata."""
        files = {
            "document": (
                name if name.endswith(".pdf") else f"{name}.pdf",
                document,
                "application/pdf",
            )
        }
        data = {"name": name}
        if password:
            data["password"] = password

        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.base_url}/api/documents",
                    headers=self.headers,
                    files=files,
                    data=data,
                )
            result = self._handle_response(response)
            return UploadDocumentResponse(**result)
        except httpx.RequestError as e:
            raise SetuClientError(message=f"Network error during upload: {e}") from e

    async def create_signature(
        self, request: CreateSignatureRequest
    ) -> CreateSignatureResponse:
        """Creates a signature request for one or more signers."""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.base_url}/api/signature",
                    headers={**self.headers, "Content-Type": "application/json"},
                    json=request.model_dump(exclude_none=True),
                )
            result = self._handle_response(response)
            return CreateSignatureResponse(**result)
        except httpx.RequestError as e:
            raise SetuClientError(
                message=f"Network error during signature creation: {e}"
            ) from e

    async def get_signature_status(self, request_id: str) -> GetSignatureStatusResponse:
        """Fetches the current status of a signature request."""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.base_url}/api/signature/{request_id}",
                    headers=self.headers,
                )
            result = self._handle_response(response)
            return GetSignatureStatusResponse(**result)
        except httpx.RequestError as e:
            raise SetuClientError(
                message=f"Network error during status check: {e}"
            ) from e

    async def get_download_url(self, request_id: str) -> GetDownloadUrlResponse:
        """Generates a temporary pre-signed S3 download URL for the signed document."""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.base_url}/api/signature/{request_id}/download",
                    headers=self.headers,
                )
            result = self._handle_response(response)
            return GetDownloadUrlResponse(**result)
        except httpx.RequestError as e:
            raise SetuClientError(
                message=f"Network error during download URL generation: {e}"
            ) from e
