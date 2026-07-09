"""
Aegis AI Memory Endpoint Handlers.
Exposes database interfaces to retrieve details from FAISS and SQLite models.
"""

from typing import List, Dict, Any
from fastapi import APIRouter, Depends
from app.core.di import inject
from app.schemas.memory import MemoryCreate, MemoryResponse, MemorySearchQuery
from app.services.memory.vector_store import VectorStoreManager

router = APIRouter()


@router.post("/save", response_model=Dict[str, str])
async def save_new_memory(
    req: MemoryCreate,
    mem_mgr: VectorStoreManager = Depends(inject(VectorStoreManager))
):
    """
    Inserts a new semantic description, generates embeddings, and saves.
    """
    vector_id = await mem_mgr.save_memory(req.content, req.category, req.source_uri)
    return {"status": "success", "vector_id": vector_id}


@router.post("/search", response_model=List[Dict[str, Any]])
async def query_vector_memories(
    req: MemorySearchQuery,
    mem_mgr: VectorStoreManager = Depends(inject(VectorStoreManager))
):
    """
    Retrieves semantic contexts based on similarity indices.
    """
    results = await mem_mgr.query_memories(req.query, limit=req.limit)
    return results
