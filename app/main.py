import asyncio
from fastapi import FastAPI
from app.api.endpoints import auth, bots, files, knowledge
from app.bots.manager import start_bots
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Start bot manager in the background
    bot_task = asyncio.create_task(start_bots())
    yield
    # Cleanup (optional)
    bot_task.cancel()

app = FastAPI(title="SalesAgent AI", lifespan=lifespan)

app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(bots.router, prefix="/bots", tags=["bots"])
app.include_router(files.router, prefix="/files", tags=["files"])
app.include_router(knowledge.router, prefix="/knowledge", tags=["knowledge"])

@app.get("/")
async def root():
    return {"message": "SalesAgent AI is running"}
