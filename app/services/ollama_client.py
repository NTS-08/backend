import httpx
from typing import Dict, Any, Optional
import json

class OllamaClient:
    def __init__(self, base_url: str = "http://localhost:11434"):
        self.base_url = base_url
        self.client = httpx.AsyncClient(timeout=120.0)
    
    async def is_available(self) -> bool:
        """Check if Ollama server is available"""
        try:
            response = await self.client.get(f"{self.base_url}/api/tags", timeout=5.0)
            return response.status_code == 200
        except Exception as e:
            print(f"Ollama not available at {self.base_url}: {e}")
            return False
    
    async def generate(
        self,
        model: str,
        prompt: str,
        system: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2000
    ) -> str:
        """Generate completion using Ollama"""
        
        # Check if Ollama is available
        if not await self.is_available():
            return "⚠️ Ollama is not running. Please start Ollama on your host machine and ensure it's accessible from Docker."
        
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        
        payload = {
            "model": model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens
            }
        }
        
        try:
            response = await self.client.post(
                f"{self.base_url}/api/chat",
                json=payload
            )
            response.raise_for_status()
            result = response.json()
            return result["message"]["content"]
        except httpx.ConnectError as e:
            print(f"Ollama connection error: {e}")
            return f"⚠️ Cannot connect to Ollama at {self.base_url}. Make sure Ollama is running on your host machine."
        except httpx.HTTPStatusError as e:
            print(f"Ollama HTTP error: {e}")
            if e.response.status_code == 404:
                return f"⚠️ Model '{model}' not found. Please pull it first: ollama pull {model}"
            return f"⚠️ Ollama error: {e.response.text}"
        except Exception as e:
            print(f"Ollama error: {e}")
            return f"⚠️ Error generating response: {str(e)}"
    
    async def pull_model(self, model: str):
        """Pull a model from Ollama registry"""
        payload = {"name": model, "stream": False}
        
        try:
            response = await self.client.post(
                f"{self.base_url}/api/pull",
                json=payload
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Error pulling model: {e}")
            return None
    
    async def list_models(self):
        """List available models"""
        try:
            response = await self.client.get(f"{self.base_url}/api/tags")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Error listing models: {e}")
            return {"models": []}
