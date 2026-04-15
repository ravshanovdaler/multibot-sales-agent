import asyncio
from sqlalchemy import text
from app.db.base import engine, Base
from app.db.models import User, TelegramBot, Document, DocumentChunk # Import all models to register them

async def init_db():
    async with engine.begin() as conn:
        # Enable pgvector extension
        await conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        # Create all tables
        await conn.run_sync(Base.metadata.create_all)
        # Add HNSW index for vector similarity search
        await conn.execute(text("CREATE INDEX IF NOT EXISTS document_chunks_embedding_idx ON document_chunks USING hnsw (embedding vector_cosine_ops)"))
    print("Database initialized successfully.")

if __name__ == "__main__":
    asyncio.run(init_db())
