import os
from pypdf import PdfReader
from docx import Document as DocxDocument
from sqlalchemy.future import select
from app.db.base import async_session_local
from app.db.models import Document, DocumentChunk
from app.services.ai import get_embedding

def extract_text(file_path: str) -> str:
    if file_path.endswith('.pdf'):
        reader = PdfReader(file_path)
        text = ""
        for page in reader.pages:
            text += page.extract_text() or ""
        return text
    elif file_path.endswith('.docx'):
        doc = DocxDocument(file_path)
        return "\n".join([para.text for para in doc.paragraphs])
    return ""

def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 100) -> list:
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start += (chunk_size - overlap)
    return chunks

async def process_document(document_id: int, user_id: int):
    async with async_session_local() as db:
        result = await db.execute(select(Document).where(Document.id == document_id))
        doc = result.scalars().first()
        if not doc:
            return

        text = extract_text(doc.file_path)
        chunks = chunk_text(text)
        
        for chunk_content in chunks:
            embedding = await get_embedding(chunk_content)
            chunk = DocumentChunk(
                document_id=doc.id,
                content=chunk_content,
                embedding=embedding
            )
            db.add(chunk)
        
        await db.commit()
