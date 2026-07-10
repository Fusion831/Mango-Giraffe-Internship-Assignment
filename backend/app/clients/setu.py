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
        self.headers = settings.setu_headers
        self.client = httpx.AsyncClient(
            base_url=self.base_url,
            headers=self.headers,
            timeout=30.0,
        )

    # TEMP DEBUG
    def _log_request(
        self,
        method: str,
        path: str,
        headers: dict | None = None,
        json_body: dict | None = None,
        files: dict | None = None,
        data: dict | None = None,
    ):
        full_url = f"{self.base_url}{path}"
        logger.info("========== TEMP DEBUG: SETU REQUEST ==========")
        logger.info(f"Method: {method}")
        logger.info(f"Full URL: {full_url}")
        
        req_headers = {**self.headers}
        if headers:
            req_headers.update(headers)
            
        masked_headers = {}
        for k, v in req_headers.items():
            if k.lower() == "x-client-secret":
                masked_headers[k] = "********"
            else:
                masked_headers[k] = v
        logger.info(f"Headers: {masked_headers}")
        
        if json_body is not None:
            logger.info("Content-Type: application/json")
            logger.info(f"Body: {json_body}")
        elif files is not None:
            logger.info("Content-Type: multipart/form-data")
            for field_name, file_info in files.items():
                if isinstance(file_info, tuple) and len(file_info) >= 3:
                    fname, fcontent, ftype = file_info
                    fsize = len(fcontent) if isinstance(fcontent, bytes) else "unknown"
                    logger.info(f"Multipart field: {field_name} (Filename: {fname}, Size: {fsize} bytes, Type: {ftype})")
                else:
                    logger.info(f"Multipart field: {field_name}")
            if data:
                logger.info(f"Multipart form data: {data}")
        else:
            logger.info("Content-Type: None")
        logger.info("==============================================")

    def _log_response(self, response: httpx.Response):
        logger.info("========== TEMP DEBUG: SETU RESPONSE ==========")
        logger.info(f"Status Code: {response.status_code}")
        logger.info(f"Headers: {dict(response.headers)}")
        logger.info(f"Raw Response Body: {response.text}")
        try:
            body_json = response.json()
            logger.info(f"Parsed JSON: {body_json}")
        except Exception as e:
            logger.info(f"JSON parsing failed: {e}")
        logger.info("===============================================")

    def _log_exception(self, endpoint: str, url: str, e: SetuClientError):
        logger.error("========== TEMP DEBUG: SETU CLIENT EXCEPTION ==========")
        logger.error(f"Endpoint: {endpoint}")
        logger.error(f"URL: {url}")
        logger.error(f"Status Code: {e.status_code}")
        logger.error(f"Response Body: {e.response_body}")
        logger.error(f"Exception message: {e}")
        logger.error("======================================================")
    # TEMP DEBUG

    def _handle_response(self, response: httpx.Response, endpoint: str) -> dict:
        """Helper to validate the response and parse JSON."""
        # TEMP DEBUG
        try:
            req = response.request
            masked_req_headers = {}
            for k, v in req.headers.items():
                if k.lower() == "x-client-secret":
                    masked_req_headers[k] = "********"
                else:
                    masked_req_headers[k] = v
            logger.info("========== TEMP DEBUG: OUTGOING REQUEST DETAILS ==========")
            logger.info(f"Request URL: {req.url}")
            logger.info(f"Request Method: {req.method}")
            logger.info(f"Host: {masked_req_headers.get('Host') or masked_req_headers.get('host')}")
            logger.info(f"Accept: {masked_req_headers.get('Accept') or masked_req_headers.get('accept')}")
            logger.info(f"User-Agent: {masked_req_headers.get('User-Agent') or masked_req_headers.get('user-agent')}")
            logger.info(f"Content-Type: {masked_req_headers.get('Content-Type') or masked_req_headers.get('content-type')}")
            logger.info(f"x-client-id: {masked_req_headers.get('x-client-id')}")
            logger.info(f"x-product-instance-id: {masked_req_headers.get('x-product-instance-id')}")
            logger.info("==========================================================")
        except Exception as log_err:
            logger.error(f"Failed to log request details: {log_err}")

        self._log_response(response)
        # TEMP DEBUG
        try:
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            # TEMP DEBUG
            logger.error("SETU RESPONSE:")
            logger.error(response.text)
            if not response.text:
                logger.error("SETU EMPTY BODY RESPONSE HEADERS:")
                logger.error(response.headers)
                logger.error("SETU EMPTY BODY RESPONSE CONTENT:")
                logger.error(response.content)
                logger.info("========== TEMP DEBUG: CREDENTIAL CHECK ON EMPTY BODY ==========")
                logger.info(f"SETU_BASE_URL: {settings.SETU_BASE_URL}")
                logger.info(f"SETU_CLIENT_ID repr: {repr(settings.SETU_CLIENT_ID)}")
                logger.info(f"SETU_PRODUCT_INSTANCE_ID repr: {repr(settings.SETU_PRODUCT_INSTANCE_ID)}")
                logger.info(f"SETU_CLIENT_SECRET bool: {bool(settings.SETU_CLIENT_SECRET)}")
                logger.info("================================================================")
            raise SetuClientError(
                message=response.text or "Empty response body from Setu",
                status_code=response.status_code,
                response_body=response.text,
            ) from e
            # TEMP DEBUG
        except Exception as e:
            # TEMP DEBUG
            err = SetuClientError(
                message=f"Failed to parse Setu API response: {e}",
                status_code=response.status_code,
                response_body=response.text,
            )
            self._log_exception(endpoint, str(response.url), err)
            raise err from e
            # TEMP DEBUG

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
        self._log_request("POST", "/api/documents", files=files, data=data)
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
            err = SetuClientError(message=f"Network error during upload: {e}")
            self._log_exception("/api/documents", f"{self.base_url}/api/documents", err)
            raise err from e
            # TEMP DEBUG

    async def create_signature(
        self, request: CreateSignatureRequest
    ) -> SignatureRequestResponse:
        """Creates a signature request for one or more signers."""
        json_data = request.model_dump(exclude_none=True)
        # TEMP DEBUG
        self._log_request("POST", "/api/signature", json_body=json_data)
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
            err = SetuClientError(
                message=f"Network error during signature creation: {e}"
            )
            self._log_exception("/api/signature", f"{self.base_url}/api/signature", err)
            raise err from e
            # TEMP DEBUG

    async def get_signature_status(self, request_id: str) -> SignatureRequestResponse:
        """Fetches the current status of a signature request."""
        # TEMP DEBUG
        self._log_request("GET", f"/api/signature/{request_id}")
        # TEMP DEBUG
        try:
            response = await self.client.get(
                f"/api/signature/{request_id}",
            )
            result = self._handle_response(response, f"/api/signature/{request_id}")
            return SignatureRequestResponse(**result)
        except httpx.RequestError as e:
            # TEMP DEBUG
            err = SetuClientError(
                message=f"Network error during status check: {e}"
            )
            self._log_exception(f"/api/signature/{request_id}", f"{self.base_url}/api/signature/{request_id}", err)
            raise err from e
            # TEMP DEBUG

    async def get_download_url(self, request_id: str) -> GetDownloadUrlResponse:
        """Generates a temporary pre-signed S3 download URL for the signed document."""
        # TEMP DEBUG
        self._log_request("GET", f"/api/signature/{request_id}/download")
        # TEMP DEBUG
        try:
            response = await self.client.get(
                f"/api/signature/{request_id}/download",
            )
            result = self._handle_response(response, f"/api/signature/{request_id}/download")
            return GetDownloadUrlResponse(**result)
        except httpx.RequestError as e:
            # TEMP DEBUG
            err = SetuClientError(
                message=f"Network error during download URL generation: {e}"
            )
            self._log_exception(f"/api/signature/{request_id}/download", f"{self.base_url}/api/signature/{request_id}/download", err)
            raise err from e
            # TEMP DEBUG


setu_client = SetuClient()
