import os
import shutil
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.db.base import get_db
from app.db.models import Document, User
from app.api.endpoints.auth import get_current_user
from app.api.schemas import DocumentResponse
from app.core.config import settings
from app.services.ingestion import process_document
from typing import List

router = APIRouter()

@router.get("/", response_model=List[DocumentResponse])
async def list_files(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(select(Document).where(Document.owner_id == current_user.id))
    return result.scalars().all()

@router.post("/upload")
async def upload_file(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if not file.filename.endswith(('.pdf', '.docx')):
        raise HTTPException(status_code=400, detail="Only PDF and DOCX files are allowed")

    user_upload_dir = os.path.join(settings.UPLOAD_DIR, str(current_user.id))
    os.makedirs(user_upload_dir, exist_ok=True)
    
    file_path = os.path.join(user_upload_dir, file.filename)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    db_doc = Document(
        owner_id=current_user.id,
        filename=file.filename,
        file_path=file_path
    )
    db.add(db_doc)
    await db.commit()
    await db.refresh(db_doc)
    
    # Process document in background
    background_tasks.add_task(process_document, db_doc.id, current_user.id)
    
    return {"id": db_doc.id, "filename": db_doc.filename, "status": "processing"}

@router.delete("/{file_id}")
async def delete_file(
    file_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(
        select(Document).where(Document.id == file_id, Document.owner_id == current_user.id)
    )
    db_doc = result.scalars().first()
    if not db_doc:
        raise HTTPException(status_code=404, detail="File not found")
    
    # Delete from filesystem
    if os.path.exists(db_doc.file_path):
        os.remove(db_doc.file_path)
    
    # Delete from database (cascade will handle chunks)
    await db.delete(db_doc)
    await db.commit()
    
    return {"status": "deleted", "id": file_id}
