import sys
import os
import asyncio
import httpx
from bs4 import BeautifulSoup

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services.knowledge_base_service import KnowledgeBaseService

async def scrape_gainhub():
    """Scrape information from GainHub website and add to knowledge base"""
    
    print("🌐 Fetching information from https://gain-hub.com...")
    
    kb_service = KnowledgeBaseService()
    
    try:
        async with httpx.AsyncClient(timeout=30.0, follow_redirects=True) as client:
            response = await client.get("https://gain-hub.com")
            
            if response.status_code != 200:
                print(f"❌ Failed to fetch website: HTTP {response.status_code}")
                return
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Remove unwanted elements
            for element in soup(['script', 'style', 'nav', 'footer', 'header']):
                element.decompose()
            
            # Extract main content
            main_content = soup.find('main') or soup.find('body')
            
            if not main_content:
                print("❌ Could not find main content on website")
                return
            
            # Extract paragraphs
            paragraphs = main_content.find_all(['p', 'h1', 'h2', 'h3', 'li'])
            
            documents = []
            for element in paragraphs:
                text = element.get_text(strip=True)
                
                # Only add meaningful content (more than 30 characters)
                if len(text) > 30:
                    # Determine category based on content
                    category = "general"
                    if any(word in text.lower() for word in ['contact', 'email', 'phone', 'address']):
                        category = "contact"
                    elif any(word in text.lower() for word in ['product', 'service', 'offer', 'solution']):
                        category = "products"
                    elif any(word in text.lower() for word in ['about', 'company', 'mission', 'vision']):
                        category = "about"
                    elif any(word in text.lower() for word in ['price', 'cost', 'payment', 'pricing']):
                        category = "pricing"
                    
                    documents.append({
                        "text": text,
                        "metadata": {
                            "source": "website",
                            "url": "https://gain-hub.com",
                            "category": category,
                            "element": element.name
                        }
                    })
            
            if documents:
                print(f"📝 Found {len(documents)} pieces of content")
                await kb_service.add_custom_knowledge(documents)
                print(f"✅ Successfully added {len(documents)} documents to knowledge base!")
                
                # Show sample
                print("\n📄 Sample content added:")
                for doc in documents[:3]:
                    print(f"  - {doc['text'][:100]}...")
            else:
                print("⚠️  No content found on website")
    
    except httpx.RequestError as e:
        print(f"❌ Error fetching website: {e}")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    print("=" * 60)
    print("GainHub Website Scraper")
    print("=" * 60)
    asyncio.run(scrape_gainhub())
    print("\n✨ Done! You can now test the chatbot with GainHub information.")
