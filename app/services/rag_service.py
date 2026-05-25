from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from sentence_transformers import SentenceTransformer
from typing import List, Dict
from app.core.config import settings

class RAGService:
    def __init__(self):
        self.client = QdrantClient(url=settings.QDRANT_URL)
        self.encoder = SentenceTransformer('all-MiniLM-L6-v2')
        self.collection_name = "knowledge_base"
        self.ensure_collection()
    
    def ensure_collection(self):
        collections = self.client.get_collections().collections
        if not any(c.name == self.collection_name for c in collections):
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(size=384, distance=Distance.COSINE)
            )
    
    async def retrieve(self, query: str, top_k: int = 5) -> List[Dict]:
        query_vector = self.encoder.encode(query).tolist()
        
        results = self.client.search(
            collection_name=self.collection_name,
            query_vector=query_vector,
            limit=top_k
        )
        
        return [
            {
                "text": hit.payload.get("text"),
                "metadata": hit.payload.get("metadata"),
                "score": hit.score
            }
            for hit in results
        ]
    
    async def add_documents(self, documents: List[Dict]):
        points = []
        for idx, doc in enumerate(documents):
            vector = self.encoder.encode(doc["text"]).tolist()
            points.append(
                PointStruct(
                    id=idx,
                    vector=vector,
                    payload={"text": doc["text"], "metadata": doc.get("metadata", {})}
                )
            )
        
        self.client.upsert(
            collection_name=self.collection_name,
            points=points
        )
