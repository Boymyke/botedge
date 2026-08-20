import os
import logging
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import Optional

from db.engine import get_session
from db.models import Document
from config import settings
from services.file_processor import extract_text
from services.rag_pipeline import RAGPipeline

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/knowledge", tags=["Knowledge Base"])

rag = RAGPipeline()

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".doc", ".xlsx", ".xls", ".txt", ".csv"}


class SearchQuery(BaseModel):
    query: str
    agent_id: Optional[int] = None
    top_k: int = 5


@router.get("")
async def list_documents(
    agent_id: Optional[int] = None,
    session: AsyncSession = Depends(get_session),
):
    query = select(Document).order_by(Document.uploaded_at.desc())
    if agent_id:
        query = query.where(Document.agent_id == agent_id)

    result = await session.execute(query)
    docs = result.scalars().all()
    return [
        {
            "id": d.id,
            "filename": d.original_filename,
            "file_type": d.file_type,
            "file_size": d.file_size,
            "status": d.status,
            "chunk_count": d.chunk_count,
            "agent_id": d.agent_id,
            "uploaded_at": d.uploaded_at.isoformat() if d.uploaded_at else None,
        }
        for d in docs
    ]


@router.post("/upload", status_code=201)
async def upload_document(
    file: UploadFile = File(...),
    agent_id: Optional[int] = Form(None),
    session: AsyncSession = Depends(get_session),
):
    original_name = file.filename or "unknown"
    ext = os.path.splitext(original_name)[1].lower()

    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"File type '{ext}' not supported. Allowed: {', '.join(ALLOWED_EXTENSIONS)}"
        )

    content = await file.read()
    file_size = len(content)

    import uuid
    stored_name = f"{uuid.uuid4().hex}{ext}"
    save_path = settings.upload_path / stored_name
    save_path.write_bytes(content)

    doc = Document(
        filename=stored_name,
        original_filename=original_name,
        file_type=ext.lstrip(".").upper(),
        file_size=file_size,
        status="processing",
        agent_id=agent_id,
    )
    session.add(doc)
    await session.commit()
    await session.refresh(doc)

    try:
        text = extract_text(save_path, ext)
        if not text.strip():
            doc.status = "error"
            await session.commit()
            return {"id": doc.id, "status": "error", "message": "No text content extracted from file"}

        chunk_count = rag.ingest(
            text=text,
            doc_id=str(doc.id),
            agent_id=str(agent_id) if agent_id else "global",
            metadata={"filename": original_name, "file_type": doc.file_type},
        )
        doc.status = "ready"
        doc.chunk_count = chunk_count
        await session.commit()

        return {"id": doc.id, "status": "ready", "chunk_count": chunk_count}

    except Exception as e:
        logger.error(f"Error processing document {original_name}: {e}", exc_info=True)
        doc.status = "error"
        await session.commit()
        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")


@router.delete("/{doc_id}")
async def delete_document(doc_id: int, session: AsyncSession = Depends(get_session)):
    doc = await session.get(Document, doc_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    file_path = settings.upload_path / doc.filename
    if file_path.exists():
        file_path.unlink()

    rag.delete_document(str(doc.id))

    await session.delete(doc)
    await session.commit()
    return {"deleted": True}


@router.post("/search")
async def search_knowledge(data: SearchQuery):
    results = rag.search(
        query=data.query,
        agent_id=str(data.agent_id) if data.agent_id else None,
        top_k=data.top_k,
    )
    return {"query": data.query, "results": results}
