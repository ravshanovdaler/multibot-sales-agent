from sqlalchemy.future import select
from app.db.base import async_session_local
from app.db.models import DocumentChunk, Document
from app.services.ai import get_embedding

async def get_relevant_context(query: str, user_id: int, limit: int = 5) -> str:
    query_embedding = await get_embedding(query)
    
    async with async_session_local() as db:
        # We need to filter by document owner (user_id)
        # Using pgvector's cosine distance <->
        # Note: We join with Document to filter by owner_id
        stmt = (
            select(DocumentChunk.content)
            .join(Document)
            .where(Document.owner_id == user_id)
            .order_by(DocumentChunk.embedding.cosine_distance(query_embedding))
            .limit(limit)
        )
        result = await db.execute(stmt)
        chunks = result.scalars().all()
        return "\n---\n".join(chunks)
