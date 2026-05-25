from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict
from app.services.knowledge_base_service import KnowledgeBaseService

router = APIRouter()
kb_service = KnowledgeBaseService()

class KnowledgeDocument(BaseModel):
    text: str
    metadata: Dict = {}

class AddKnowledgeRequest(BaseModel):
    documents: List[KnowledgeDocument]

@router.post("/initialize")
async def initialize_knowledge_base():
    """Initialize the knowledge base with default company information"""
    try:
        await kb_service.initialize_knowledge_base()
        return {"status": "success", "message": "Knowledge base initialized"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/add")
async def add_knowledge(request: AddKnowledgeRequest):
    """Add custom documents to the knowledge base"""
    try:
        docs = [{"text": doc.text, "metadata": doc.metadata} for doc in request.documents]
        await kb_service.add_custom_knowledge(docs)
        return {"status": "success", "message": f"Added {len(docs)} documents"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/search")
async def search_knowledge(query: str, top_k: int = 5):
    """Search the knowledge base"""
    try:
        results = await kb_service.search_knowledge(query, top_k)
        return {"results": results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
