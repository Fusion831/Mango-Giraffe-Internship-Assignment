import logging
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.clients.setu import SetuClientError, setu_client
from app.models.signature_request import SignatureRequest
from app.schemas.contract import SignatureStatusResponse

logger = logging.getLogger(__name__)


class StatusService:
    """Service to fetch the latest signature status, synchronize the database, and return a clean response."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_latest_status(
        self, signature_request_id: str
    ) -> SignatureStatusResponse:
        """Fetches the latest signature status, updates the database if changed, and returns a client response."""
        # 1. Look up the signature request in the database by Setu signature_request_id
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

        # 2. Fetch the latest status from Setu
        try:
            sig_resp = await setu_client.get_signature_status(
                db_req.signature_request_id
            )
        except SetuClientError as e:
            logger.exception(
                f"Failed to check status for signature request '{db_req.signature_request_id}' on Setu: {e.response_body}"
            )
            raise HTTPException(
                status_code=502,
                detail=f"Failed to fetch signature status from Setu: {e}",
            ) from e

        # 3. Synchronize status with PostgreSQL if different
        if db_req.status != sig_resp.status:
            db_req.status = sig_resp.status
            try:
                await self.db.commit()
                await self.db.refresh(db_req)
            except Exception:
                await self.db.rollback()
                logger.exception("Failed to update status in database")

        # 4. Construct client-friendly response.
        # Currently, only single-signer flows are supported, so we extract the first signer's info.
        signer = sig_resp.signers[0] if sig_resp.signers else None
        signer_status = signer.status if signer else None
        signer_url = signer.url if signer else None
        signed_at = (
            signer.signatureDetails.timeStamp
            if (signer and signer.signatureDetails)
            else None
        )

        return SignatureStatusResponse(
            signatureRequestId=db_req.signature_request_id,
            documentId=db_req.document_id,
            status=sig_resp.status,
            signerStatus=signer_status,
            signerUrl=signer_url if signer_status == "pending" else None,
            signedAt=signed_at,
        )
