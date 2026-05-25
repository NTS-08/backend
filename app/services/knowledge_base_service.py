from typing import List, Dict
from app.services.rag_service import RAGService

class KnowledgeBaseService:
    """Service for managing company knowledge base"""
    
    def __init__(self):
        self.rag_service = RAGService()
    
    async def initialize_knowledge_base(self):
        """Initialize with company information"""
        
        # GainHub company information
        company_docs = [
            {
                "text": "GainHub is a technology company providing innovative solutions and services. Visit https://gain-hub.com for more information about our offerings.",
                "metadata": {"category": "company_info", "type": "about"}
            },
            {
                "text": "For customer support and inquiries, contact us at care@gain-hub.com. Our support team is ready to assist you with any questions.",
                "metadata": {"category": "support", "type": "contact"}
            },
            {
                "text": "GainHub contact email: care@gain-hub.com. Website: https://gain-hub.com",
                "metadata": {"category": "contact", "type": "info"}
            },
            {
                "text": "GainHub offers a range of products and services tailored to meet your business needs. Contact us at care@gain-hub.com to learn more about our solutions.",
                "metadata": {"category": "products", "type": "catalog"}
            },
            {
                "text": "We provide flexible pricing options and customized packages based on your requirements. Reach out to our team at care@gain-hub.com for detailed pricing information.",
                "metadata": {"category": "pricing", "type": "policy"}
            },
            {
                "text": "GainHub is committed to delivering excellence and innovation. Our mission is to empower businesses with cutting-edge technology. Contact: care@gain-hub.com",
                "metadata": {"category": "company_info", "type": "mission"}
            }
        ]
        
        # Add documents to vector database
        await self.rag_service.add_documents(company_docs)
        print(f"✅ Initialized knowledge base with {len(company_docs)} documents for GainHub")
    
    async def add_custom_knowledge(self, documents: List[Dict]):
        """Add custom knowledge to the system"""
        await self.rag_service.add_documents(documents)
    
    async def search_knowledge(self, query: str, top_k: int = 3) -> List[Dict]:
        """Search the knowledge base"""
        return await self.rag_service.retrieve(query, top_k)
