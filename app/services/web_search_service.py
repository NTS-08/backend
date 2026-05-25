import httpx
from typing import List, Dict, Optional
import json
from bs4 import BeautifulSoup

class WebSearchService:
    """Service for fetching real-time information from the web"""
    
    def __init__(self):
        self.client = httpx.AsyncClient(timeout=30.0, follow_redirects=True)
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
    
    async def search_duckduckgo(self, query: str, max_results: int = 5) -> List[Dict]:
        """Search using DuckDuckGo (no API key needed)"""
        try:
            url = "https://html.duckduckgo.com/html/"
            data = {'q': query}
            
            response = await self.client.post(url, data=data, headers=self.headers)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                results = []
                
                for result in soup.find_all('div', class_='result')[:max_results]:
                    title_elem = result.find('a', class_='result__a')
                    snippet_elem = result.find('a', class_='result__snippet')
                    
                    if title_elem:
                        results.append({
                            'title': title_elem.get_text(strip=True),
                            'url': title_elem.get('href', ''),
                            'snippet': snippet_elem.get_text(strip=True) if snippet_elem else ''
                        })
                
                return results
        except Exception as e:
            print(f"DuckDuckGo search error: {e}")
        
        return []
    
    async def search_serper(self, query: str, api_key: str) -> List[Dict]:
        """Search using Serper API (requires API key)"""
        try:
            url = "https://google.serper.dev/search"
            headers = {
                'X-API-KEY': api_key,
                'Content-Type': 'application/json'
            }
            payload = {'q': query, 'num': 5}
            
            response = await self.client.post(url, json=payload, headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                results = []
                
                for item in data.get('organic', [])[:5]:
                    results.append({
                        'title': item.get('title', ''),
                        'url': item.get('link', ''),
                        'snippet': item.get('snippet', '')
                    })
                
                return results
        except Exception as e:
            print(f"Serper search error: {e}")
        
        return []
    
    async def fetch_webpage_content(self, url: str) -> Optional[str]:
        """Fetch and extract main content from a webpage"""
        try:
            response = await self.client.get(url, headers=self.headers, timeout=10.0)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # Remove script and style elements
                for script in soup(["script", "style", "nav", "footer", "header"]):
                    script.decompose()
                
                # Get text
                text = soup.get_text(separator=' ', strip=True)
                
                # Clean up whitespace
                lines = (line.strip() for line in text.splitlines())
                chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
                text = ' '.join(chunk for chunk in chunks if chunk)
                
                # Return first 2000 characters
                return text[:2000]
        except Exception as e:
            print(f"Error fetching webpage: {e}")
        
        return None
    
    async def get_current_information(self, query: str, serper_api_key: Optional[str] = None) -> Dict:
        """Get current information from the web"""
        
        # Try Serper first if API key is available
        if serper_api_key:
            results = await self.search_serper(query, serper_api_key)
        else:
            # Fallback to DuckDuckGo
            results = await self.search_duckduckgo(query)
        
        if not results:
            return {
                "success": False,
                "message": "No search results found"
            }
        
        # Format results for LLM
        formatted_results = []
        for i, result in enumerate(results[:3], 1):
            formatted_results.append(
                f"{i}. {result['title']}\n   {result['snippet']}\n   Source: {result['url']}"
            )
        
        return {
            "success": True,
            "query": query,
            "results": "\n\n".join(formatted_results),
            "sources": [r['url'] for r in results[:3]]
        }
    
    async def should_search_web(self, query: str) -> bool:
        """Determine if query needs web search"""
        
        # Keywords that indicate need for current information
        current_keywords = [
            'today', 'now', 'current', 'latest', 'recent', 'update',
            'price', 'rate', 'news', 'weather', 'stock', 'market',
            'what is', 'who is', 'when is', 'where is', 'how to'
        ]
        
        query_lower = query.lower()
        
        # Check if query contains current-info keywords
        for keyword in current_keywords:
            if keyword in query_lower:
                return True
        
        # Check if query is asking for factual information
        question_words = ['what', 'who', 'when', 'where', 'why', 'how', 'which']
        if any(query_lower.startswith(word) for word in question_words):
            return True
        
        return False
