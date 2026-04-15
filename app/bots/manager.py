import asyncio
import logging
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from sqlalchemy.future import select
from app.db.base import async_session_local
from app.db.models import TelegramBot
from app.services.retrieval import get_relevant_context
from app.services.ai import generate_answer

logger = logging.getLogger(__name__)

# We will create a fresh dispatcher for each bot to ensure they are isolated and can be started/stopped independently
def create_dispatcher():
    dp = Dispatcher()

    @dp.message(Command("start"))
    async def cmd_start(message: types.Message):
        await message.answer("Hello! I am your AI Sales Agent. Ask me anything about our company products or services.")

    @dp.message()
    async def handle_message(message: types.Message, bot: Bot):
        logger.info(f"Received message in bot {bot.id}: {message.text[:50]}")
        token = bot.token
        async with async_session_local() as db:
            result = await db.execute(select(TelegramBot).where(TelegramBot.token == token))
            db_bot = result.scalars().first()
            if not db_bot:
                logger.warning(f"Bot with token ...{token[-5:]} not found in DB")
                return

            user_id = db_bot.owner_id
            query = message.text
            if not query:
                return

            try:
                # RAG logic
                context = await get_relevant_context(query, user_id)
                answer = await generate_answer(query, context)
                await message.answer(answer)
            except Exception as e:
                logger.error(f"Error generating answer: {e}")
                await message.answer("Sorry, I encountered an error while processing your request.")
    
    return dp

active_bots = {} # token -> Task

_manager_running = False

async def start_bots():
    global _manager_running
    if _manager_running:
        logger.warning("Bot manager is already running, skipping second start.")
        return
    _manager_running = True
    
    logger.info("Bot manager started loop")
    while True:
        try:
            async with async_session_local() as db:
                result = await db.execute(select(TelegramBot).where(TelegramBot.is_active == True))
                bots_in_db = result.scalars().all()
                
            db_tokens = {b.token for b in bots_in_db}
            
            # Start new bots
            for db_bot in bots_in_db:
                if db_bot.token not in active_bots:
                    logger.info(f"Starting bot: {db_bot.name} (...{db_bot.token[-5:]})")
                    bot = Bot(token=db_bot.token)
                    dp = create_dispatcher()
                    
                    # Run polling in a dedicated task
                    task = asyncio.create_task(dp.start_polling(bot))
                    active_bots[db_bot.token] = {
                        "task": task,
                        "name": db_bot.name,
                        "id": db_bot.id
                    }
            
            # Stop deactivated bots
            for token in list(active_bots.keys()):
                if token not in db_tokens:
                    logger.info(f"Stopping bot: {active_bots[token]['name']}")
                    active_bots[token]["task"].cancel()
                    del active_bots[token]

        except Exception as e:
            logger.error(f"Error in start_bots manager: {e}")
            
        await asyncio.sleep(20)

def get_active_bots_status():
    return [
        {"id": info["id"], "name": info["name"], "status": "active"} 
        for token, info in active_bots.items()
    ]
