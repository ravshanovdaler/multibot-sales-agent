from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.db.base import get_db
from app.db.models import Knowledge, User
from app.api.schemas import KnowledgeCreate, KnowledgeResponse, KnowledgeUpdate
from app.api.endpoints.auth import get_current_user
from app.services.ai import get_embedding
from typing import List

router = APIRouter()

@router.post("/", response_model=KnowledgeResponse)
async def create_knowledge(
    knowledge_in: KnowledgeCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    embedding = await get_embedding(knowledge_in.content)
    db_knowledge = Knowledge(
        owner_id=current_user.id,
        title=knowledge_in.title,
        content=knowledge_in.content,
        embedding=embedding
    )
    db.add(db_knowledge)
    await db.commit()
    await db.refresh(db_knowledge)
    return db_knowledge

@router.get("/", response_model=List[KnowledgeResponse])
async def list_knowledge(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(select(Knowledge).where(Knowledge.owner_id == current_user.id))
    return result.scalars().all()

@router.put("/{knowledge_id}", response_model=KnowledgeResponse)
async def update_knowledge(
    knowledge_id: int,
    knowledge_in: KnowledgeUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(
        select(Knowledge).where(Knowledge.id == knowledge_id, Knowledge.owner_id == current_user.id)
    )
    db_knowledge = result.scalars().first()
    if not db_knowledge:
        raise HTTPException(status_code=404, detail="Knowledge entry not found")
    
    update_data = knowledge_in.model_dump(exclude_unset=True)
    
    # If content changed, update embedding
    if "content" in update_data:
        update_data["embedding"] = await get_embedding(update_data["content"])
        
    for field, value in update_data.items():
        setattr(db_knowledge, field, value)
    
    await db.commit()
    await db.refresh(db_knowledge)
    return db_knowledge

@router.delete("/{knowledge_id}")
async def delete_knowledge(
    knowledge_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(
        select(Knowledge).where(Knowledge.id == knowledge_id, Knowledge.owner_id == current_user.id)
    )
    db_knowledge = result.scalars().first()
    if not db_knowledge:
        raise HTTPException(status_code=404, detail="Knowledge entry not found")
    
    await db.delete(db_knowledge)
    await db.commit()
    return {"status": "deleted", "id": knowledge_id}
