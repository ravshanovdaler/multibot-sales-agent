from sqlalchemy.future import select
from sqlalchemy import union_all, literal_column
from app.db.base import async_session_local
from app.db.models import DocumentChunk, Document, Knowledge
from app.services.ai import get_embedding

async def get_relevant_context(query: str, user_id: int, limit: int = 5) -> str:
    query_embedding = await get_embedding(query)
    
    async with async_session_local() as db:
        # 1. Search in DocumentChunks
        doc_stmt = (
            select(DocumentChunk.content, DocumentChunk.embedding.cosine_distance(query_embedding).label("dist"))
            .join(Document)
            .where(Document.owner_id == user_id)
        )
        
        # 2. Search in Knowledge
        know_stmt = (
            select(Knowledge.content, Knowledge.embedding.cosine_distance(query_embedding).label("dist"))
            .where(Knowledge.owner_id == user_id)
        )
        
        # Combine and take top matches
        # Note: SQLAlchemy union_all might be tricky with pgvector expressions in some versions,
        # so we'll execute them separately and combine in Python or use a CTE if needed.
        # For simplicity and robustness, let's fetch from both and sort in Python.
        
        res_docs = await db.execute(doc_stmt.order_by("dist").limit(limit))
        res_know = await db.execute(know_stmt.order_by("dist").limit(limit))
        
        results = []
        for r in res_docs.all():
            results.append({"content": r.content, "dist": r.dist})
        for r in res_know.all():
            results.append({"content": r.content, "dist": r.dist})
            
        # Sort by distance (smaller is better for cosine distance)
        results.sort(key=lambda x: x["dist"])
        
        top_chunks = [r["content"] for r in results[:limit]]
        return "\n---\n".join(top_chunks)
