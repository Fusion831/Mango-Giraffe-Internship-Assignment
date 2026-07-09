from fastapi import APIRouter, Depends, File, Form, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.contract import ContractUploadResponse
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
