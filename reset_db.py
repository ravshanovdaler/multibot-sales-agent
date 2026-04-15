import asyncio
from sqlalchemy import text
from app.db.base import engine, Base
from app.db.models import User, TelegramBot, Document, DocumentChunk

async def reset_db():
    async with engine.begin() as conn:
        print("Dropping old tables...")
        await conn.execute(text("DROP TABLE IF EXISTS document_chunks, documents, telegram_bots, users CASCADE"))
        
        print("Creating extension and new tables...")
        await conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        await conn.run_sync(Base.metadata.create_all)
        
        print("Adding HNSW index for new 3072-dimension vectors...")
        await conn.execute(text("CREATE INDEX IF NOT EXISTS document_chunks_embedding_idx ON document_chunks USING hnsw (embedding vector_cosine_ops)"))
        
    print("Database Reset Successfully.")

if __name__ == "__main__":
    asyncio.run(reset_db())
