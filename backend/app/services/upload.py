import logging
from fastapi import HTTPException, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.clients.setu import setu_client, SetuClientError
from app.models.signature_request import SignatureRequest
from app.schemas.contract import ContractUploadResponse
from app.schemas.setu import CreateSignatureRequest, SignatureConfig, SignerRequest

logger = logging.getLogger(__name__)


class UploadService:
    """Service orchestrating the upload, Setu document/signature creation, and metadata persistence workflow."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def upload_and_initiate(
        self,
        document: UploadFile,
        signer_identifier: str,
        signer_display_name: str,
        redirect_url: str,
    ) -> ContractUploadResponse:
        """Validates the document, uploads to Setu, creates signature session, and persists metadata in database."""
        if not document.filename or not document.filename.lower().endswith(".pdf"):
            raise HTTPException(
                status_code=400,
                detail="Invalid file format. Only PDF files are allowed.",
            )
        try:
            document_bytes = await document.read()
        except Exception as e:
            logger.exception("Failed to read uploaded file")
            raise HTTPException(
                status_code=400, detail="Failed to read uploaded file."
            ) from e
        try:
            upload_resp = await setu_client.upload_document(
                document=document_bytes, name=document.filename
            )
        except SetuClientError as e:
            logger.exception(f"Setu document upload failed: {e.response_body}")
            raise HTTPException(
                status_code=502,
                detail=f"Failed to upload document to Setu: {e}",
            ) from e
        signer = SignerRequest(
            identifier=signer_identifier,
            displayName=signer_display_name,
            signature=SignatureConfig(
                height=60, width=180, position="bottom-left", onPages=["1"]
            ),
        )
        request_payload = CreateSignatureRequest(
            documentId=upload_resp.id,
            redirectUrl=redirect_url,
            signers=[signer],
        )

        try:
            sig_resp = await setu_client.create_signature(request_payload)
        except SetuClientError as e:
            logger.exception(f"Setu signature creation failed: {e.response_body}")
            raise HTTPException(
                status_code=502,
                detail=f"Failed to initiate signature session: {e}",
            ) from e
        signer_url = None
        if sig_resp.signers:
            signer_url = sig_resp.signers[0].url
        db_req = SignatureRequest(
            document_id=upload_resp.id,
            signature_request_id=sig_resp.id,
            signer_url=signer_url,
            status=sig_resp.status,
        )

        try:
            self.db.add(db_req)
            await self.db.commit()
            await self.db.refresh(db_req)
        except Exception as e:
            await self.db.rollback()
            logger.exception("Database persistence failed")
            raise HTTPException(
                status_code=500,
                detail="Failed to save signature request to the database.",
            ) from e

        return ContractUploadResponse(
            id=db_req.id,
            document_id=db_req.document_id,
            signature_request_id=db_req.signature_request_id,
            signer_url=db_req.signer_url,
            status=db_req.status,
            created_at=db_req.created_at,
            updated_at=db_req.updated_at,
        )
