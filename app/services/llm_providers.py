from abc import ABC, abstractmethod
from typing import Dict, Any
from app.services.ollama_client import OllamaClient
from app.core.config import settings

class BaseLLMProvider(ABC):
    @abstractmethod
    async def generate(self, prompt: str, context: Dict[str, Any]) -> str:
        pass

class GPT4Provider(BaseLLMProvider):
    def __init__(self):
        self.ollama = OllamaClient(settings.OLLAMA_URL)
        self.model = "llama3.1:70b"  # Fallback to Llama for complex reasoning
    
    async def generate(self, prompt: str, context: Dict[str, Any]) -> str:
        system = "You are an expert AI assistant specialized in complex reasoning and strategic decision-making."
        return await self.ollama.generate(self.model, prompt, system, temperature=0.7)

class LlamaProvider(BaseLLMProvider):
    def __init__(self):
        self.ollama = OllamaClient(settings.OLLAMA_URL)
        self.model = "llama3.1:70b"
    
    async def generate(self, prompt: str, context: Dict[str, Any]) -> str:
        system = "You are a secure enterprise AI assistant with access to private company data. Maintain confidentiality."
        return await self.ollama.generate(self.model, prompt, system, temperature=0.5)

class DeepSeekProvider(BaseLLMProvider):
    def __init__(self):
        self.ollama = OllamaClient(settings.OLLAMA_URL)
        self.model = "deepseek-r1:latest"
    
    async def generate(self, prompt: str, context: Dict[str, Any]) -> str:
        system = "You are an automation specialist. Provide clear, actionable steps for task automation."
        return await self.ollama.generate(self.model, prompt, system, temperature=0.3)

class PhiProvider(BaseLLMProvider):
    def __init__(self):
        self.ollama = OllamaClient(settings.OLLAMA_URL)
        self.model = "phi3:latest"
    
    async def generate(self, prompt: str, context: Dict[str, Any]) -> str:
        system = "You are a fast, efficient AI assistant. Provide concise, accurate responses."
        return await self.ollama.generate(self.model, prompt, system, temperature=0.6)

class MistralProvider(BaseLLMProvider):
    def __init__(self):
        self.ollama = OllamaClient(settings.OLLAMA_URL)
        self.model = "mistral:latest"
    
    async def generate(self, prompt: str, context: Dict[str, Any]) -> str:
        system = "You are a knowledge retrieval specialist. Use the provided context to answer accurately."
        
        # Add RAG context to prompt
        if context.get("knowledge_base"):
            kb_text = "\n".join([doc["text"] for doc in context["knowledge_base"]])
            prompt = f"Context:\n{kb_text}\n\nQuestion: {prompt}"
        
        return await self.ollama.generate(self.model, prompt, system, temperature=0.4)
