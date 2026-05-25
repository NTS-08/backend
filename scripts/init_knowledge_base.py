import sys
import os
import asyncio

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services.knowledge_base_service import KnowledgeBaseService

async def main():
    print("🚀 Initializing Knowledge Base...")
    
    kb_service = KnowledgeBaseService()
    await kb_service.initialize_knowledge_base()
    
    print("\n✅ Knowledge base initialized successfully!")
    print("\nYou can now add more documents by editing:")
    print("  backend/app/services/knowledge_base_service.py")
    print("\nOr add documents via API:")
    print("  POST /api/knowledge/add")

if __name__ == "__main__":
    asyncio.run(main())
