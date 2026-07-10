import httpx

from app.core.config import settings
from app.schemas.setu import (
    CreateSignatureRequest,
    GetDownloadUrlResponse,
    SignatureRequestResponse,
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


# TEMP DEBUG
import logging
logger = logging.getLogger("app.clients.setu")
# TEMP DEBUG


class SetuClient:
    """Client for interacting with the Setu Aadhaar eSign Sandbox APIs."""

    def __init__(self):
        self.base_url = settings.SETU_BASE_URL
        self.headers = {
            **settings.setu_headers,
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        self.client = httpx.AsyncClient(
            base_url=self.base_url,
            headers=self.headers,
            timeout=30.0,
        )

    # TEMP DEBUG
    def _print_request(
        self,
        method: str,
        path: str,
        headers: dict | None = None,
        json_body: dict | None = None,
        files: dict | None = None,
        data: dict | None = None,
    ):
        full_url = f"{self.base_url}{path}"
        print("========== TEMP DEBUG: OUTGOING REQUEST DETAILS ==========", flush=True)
        print(f"Request URL: {full_url}", flush=True)
        print(f"Request Method: {method}", flush=True)
        
        req_headers = {**self.headers}
        if headers:
            req_headers.update(headers)
            
        masked_headers = {}
        for k, v in req_headers.items():
            if k.lower() == "x-client-secret":
                masked_headers[k] = "********"
            else:
                masked_headers[k] = v
                
        print(f"Host: {masked_headers.get('Host') or masked_headers.get('host')}", flush=True)
        print(f"Accept: {masked_headers.get('Accept') or masked_headers.get('accept')}", flush=True)
        print(f"User-Agent: {masked_headers.get('User-Agent') or masked_headers.get('user-agent')}", flush=True)
        print(f"Content-Type: {masked_headers.get('Content-Type') or masked_headers.get('content-type')}", flush=True)
        print(f"x-client-id: {masked_headers.get('x-client-id')}", flush=True)
        print(f"x-product-instance-id: {masked_headers.get('x-product-instance-id')}", flush=True)
        print(f"Full Headers (masked): {masked_headers}", flush=True)
        
        if json_body is not None:
            print(f"Body: {json_body}", flush=True)
        elif files is not None:
            for field_name, file_info in files.items():
                if isinstance(file_info, tuple) and len(file_info) >= 3:
                    fname, fcontent, ftype = file_info
                    fsize = len(fcontent) if isinstance(fcontent, bytes) else "unknown"
                    print(f"Multipart field: {field_name} (Filename: {fname}, Size: {fsize} bytes, Type: {ftype})", flush=True)
            if data:
                print(f"Multipart data: {data}", flush=True)
        print("==========================================================", flush=True)

    def _print_response(self, response: httpx.Response):
        print("========== TEMP DEBUG: SETU RESPONSE ==========", flush=True)
        print(f"Status Code: {response.status_code}", flush=True)
        print(f"Response Headers: {dict(response.headers)}", flush=True)
        print(f"Raw Response Body: {response.text}", flush=True)
        if not response.text:
            print("SETU EMPTY BODY RESPONSE HEADERS:", flush=True)
            print(response.headers, flush=True)
            print("SETU EMPTY BODY RESPONSE CONTENT:", flush=True)
            print(response.content, flush=True)
            print("========== TEMP DEBUG: CREDENTIAL CHECK ON EMPTY BODY ==========", flush=True)
            print(f"SETU_BASE_URL: {settings.SETU_BASE_URL}", flush=True)
            print(f"SETU_CLIENT_ID repr: {repr(settings.SETU_CLIENT_ID)}", flush=True)
            print(f"SETU_PRODUCT_INSTANCE_ID repr: {repr(settings.SETU_PRODUCT_INSTANCE_ID)}", flush=True)
            print(f"SETU_CLIENT_SECRET bool: {bool(settings.SETU_CLIENT_SECRET)}", flush=True)
            print("================================================================", flush=True)
        print("===============================================", flush=True)
    # TEMP DEBUG

    def _handle_response(self, response: httpx.Response, endpoint: str) -> dict:
        """Helper to validate the response and parse JSON."""
        # TEMP DEBUG
        self._print_response(response)
        # TEMP DEBUG
        try:
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            # TEMP DEBUG
            print("SETU RESPONSE (HTTPStatusError):", flush=True)
            print(response.text, flush=True)
            raise SetuClientError(
                message=response.text or "Empty response body from Setu",
                status_code=response.status_code,
                response_body=response.text,
            ) from e
            # TEMP DEBUG
        except Exception as e:
            # TEMP DEBUG
            print(f"Failed to parse Setu API response: {e}", flush=True)
            # TEMP DEBUG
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

        # TEMP DEBUG
        self._print_request("POST", "/api/documents", files=files, data=data)
        # TEMP DEBUG

        try:
            response = await self.client.post(
                "/api/documents",
                files=files,
                data=data,
            )
            result = self._handle_response(response, "/api/documents")
            return UploadDocumentResponse(**result)
        except httpx.RequestError as e:
            # TEMP DEBUG
            print(f"Network error during upload: {e}", flush=True)
            # TEMP DEBUG
            raise SetuClientError(message=f"Network error during upload: {e}") from e

    async def create_signature(
        self, request: CreateSignatureRequest
    ) -> SignatureRequestResponse:
        """Creates a signature request for one or more signers."""
        json_data = request.model_dump(exclude_none=True)
        # TEMP DEBUG
        self._print_request("POST", "/api/signature", json_body=json_data)
        # TEMP DEBUG
        try:
            response = await self.client.post(
                "/api/signature",
                json=json_data,
            )
            result = self._handle_response(response, "/api/signature")
            return SignatureRequestResponse(**result)
        except httpx.RequestError as e:
            # TEMP DEBUG
            print(f"Network error during signature creation: {e}", flush=True)
            # TEMP DEBUG
            raise SetuClientError(
                message=f"Network error during signature creation: {e}"
            ) from e

    async def get_signature_status(self, request_id: str) -> SignatureRequestResponse:
        """Fetches the current status of a signature request."""
        # TEMP DEBUG
        self._print_request("GET", f"/api/signature/{request_id}")
        # TEMP DEBUG
        try:
            response = await self.client.get(
                f"/api/signature/{request_id}",
            )
            result = self._handle_response(response, f"/api/signature/{request_id}")
            return SignatureRequestResponse(**result)
        except httpx.RequestError as e:
            # TEMP DEBUG
            print(f"Network error during status check: {e}", flush=True)
            # TEMP DEBUG
            raise SetuClientError(
                message=f"Network error during status check: {e}"
            ) from e

    async def get_download_url(self, request_id: str) -> GetDownloadUrlResponse:
        """Generates a temporary pre-signed S3 download URL for the signed document."""
        # TEMP DEBUG
        self._print_request("GET", f"/api/signature/{request_id}/download")
        # TEMP DEBUG
        try:
            response = await self.client.get(
                f"/api/signature/{request_id}/download",
            )
            result = self._handle_response(response, f"/api/signature/{request_id}/download")
            return GetDownloadUrlResponse(**result)
        except httpx.RequestError as e:
            # TEMP DEBUG
            print(f"Network error during download URL generation: {e}", flush=True)
            # TEMP DEBUG
            raise SetuClientError(
                message=f"Network error during download URL generation: {e}"
            ) from e


setu_client = SetuClient()
