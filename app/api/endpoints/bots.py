from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.db.base import get_db
from app.db.models import TelegramBot, User
from app.api.schemas import BotCreate, BotResponse
from app.api.endpoints.auth import get_current_user
from app.bots.manager import get_active_bots_status
from typing import List

router = APIRouter()

@router.get("/status")
async def bot_status(db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    all_active = get_active_bots_status()
    # Query user's bots from DB
    result = await db.execute(select(TelegramBot.id).where(TelegramBot.owner_id == current_user.id))
    user_bot_ids = result.scalars().all()
    return [b for b in all_active if b["id"] in user_bot_ids]

@router.post("/", response_model=BotResponse)
async def add_bot(bot_in: BotCreate, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    db_bot = TelegramBot(
        owner_id=current_user.id,
        token=bot_in.token,
        name=bot_in.name
    )
    db.add(db_bot)
    try:
        await db.commit()
    except Exception:
        await db.rollback()
        raise HTTPException(status_code=400, detail="Token already exists or invalid data")
    
    await db.refresh(db_bot)
    
    # In a real scenario, we'd trigger a bot starter service here.
    # For now, we'll just return the bot object.
    
    return db_bot

@router.get("/", response_model=List[BotResponse])
async def list_bots(db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    result = await db.execute(select(TelegramBot).where(TelegramBot.owner_id == current_user.id))
    return result.scalars().all()
