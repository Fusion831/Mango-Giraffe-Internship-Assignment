from fastapi import APIRouter, Depends, File, Form, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.contract import ContractUploadResponse, SignatureStatusResponse
from app.services.status import StatusService
from app.services.upload import UploadService

router = APIRouter()


@router.post("/upload-contract", response_model=ContractUploadResponse)
async def upload_contract(
    document: UploadFile = File(...),
    signer_identifier: str = Form(...),
    signer_display_name: str = Form(...),
    redirect_url: str = Form(...),
    db: AsyncSession = Depends(get_db),
):
    """Uploads a contract PDF and initiates a Setu Aadhaar eSign session."""
    service = UploadService(db)
    return await service.upload_and_initiate(
        document=document,
        signer_identifier=signer_identifier,
        signer_display_name=signer_display_name,
        redirect_url=redirect_url,
    )


@router.get(
    "/signature-status/{signature_request_id}",
    response_model=SignatureStatusResponse,
)
async def get_signature_status(
    signature_request_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Retrieves the latest signature status from Setu, updates internal DB, and returns status details."""
    service = StatusService(db)
    return await service.get_latest_status(signature_request_id)
