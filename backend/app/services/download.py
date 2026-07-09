import logging
import httpx
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.clients.setu import SetuClientError, setu_client
from app.models.signature_request import SignatureRequest

logger = logging.getLogger(__name__)


class DownloadService:
    """Service to fetch pre-signed download URLs, proxy the file downloads, and stream PDFs back."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def download_signed_document(
        self, signature_request_id: str
    ) -> tuple[bytes, str]:
        """Validates signing completion, requests download URL from Setu, downloads document, and returns bytes."""
        
        stmt = select(SignatureRequest).where(
            SignatureRequest.signature_request_id == signature_request_id
        )
        result = await self.db.execute(stmt)
        db_req = result.scalar_one_or_none()

        if db_req is None:
            raise HTTPException(
                status_code=404,
                detail=f"Signature request '{signature_request_id}' not found in the database.",
            )
        if db_req.status != "sign_completed":
            raise HTTPException(
                status_code=400,
                detail="Only signed documents can be downloaded. Please verify the signing process is complete first.",
            )
        try:
            download_resp = await setu_client.get_download_url(signature_request_id)
            download_url = download_resp.downloadUrl
        except SetuClientError as e:
            logger.exception(
                f"Failed to generate download URL for request '{signature_request_id}': {e.response_body}"
            )
            raise HTTPException(
                status_code=502,
                detail=f"Failed to generate download URL from Setu: {e}",
            ) from e
        try:
            async with httpx.AsyncClient(timeout=30.0) as http_client:
                response = await http_client.get(download_url)
                response.raise_for_status()
                pdf_bytes = response.content
        except httpx.HTTPStatusError as e:
            logger.exception(
                f"S3 download returned error status for request '{signature_request_id}': {e.response.status_code}"
            )
            raise HTTPException(
                status_code=502,
                detail="Failed to download signed document from storage provider.",
            ) from e
        except Exception as e:
            logger.exception(
                f"Failed to download PDF from pre-signed URL for request '{signature_request_id}': {e}"
            )
            raise HTTPException(
                status_code=502,
                detail="Failed to download signed document.",
            ) from e

        filename = f"signed_{signature_request_id}.pdf"
        return pdf_bytes, filename
