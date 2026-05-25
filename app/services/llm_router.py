import asyncio
from typing import Dict, Any
from app.services.llm_providers import (
    GPT4Provider,
    LlamaProvider,
    DeepSeekProvider,
    PhiProvider,
    MistralProvider
)

class LLMRouter:
    def __init__(self):
        self.providers = {
            "gpt4": GPT4Provider(),
            "llama": LlamaProvider(),
            "deepseek": DeepSeekProvider(),
            "phi": PhiProvider(),
            "mistral": MistralProvider()
        }
    
    async def route_and_execute(
        self,
        message: str,
        context: Dict[str, Any],
        is_internal: bool,
        user_role: str = None
    ) -> Dict[str, Any]:
        # Determine complexity and route to appropriate model
        task_type = self.classify_task(message, context)
        
        model_name = self.select_model(task_type, is_internal)
        provider = self.providers[model_name]
        
        # Build prompt with context
        prompt = self.build_prompt(message, context, is_internal, user_role)
        
        # Execute
        response = await provider.generate(prompt, context)
        
        return {
            "message": response,
            "model": model_name
        }
    
    def classify_task(self, message: str, context: Dict[str, Any]) -> str:
        message_lower = message.lower()
        
        # Complex reasoning
        if any(word in message_lower for word in ["analyze", "compare", "strategy", "decision"]):
            return "complex_reasoning"
        
        # Automation
        if any(word in message_lower for word in ["create", "update", "delete", "automate"]):
            return "automation"
        
        # RAG retrieval
        if any(word in message_lower for word in ["what is", "explain", "how to", "documentation"]):
            return "rag_retrieval"
        
        # Fast response
        if len(message.split()) < 10:
            return "fast_response"
        
        # Enterprise query
        if context.get("odoo_access"):
            return "enterprise_query"
        
        return "general"
    
    def select_model(self, task_type: str, is_internal: bool) -> str:
        routing_map = {
            "complex_reasoning": "gpt4",
            "enterprise_query": "llama",
            "automation": "deepseek",
            "fast_response": "phi",
            "rag_retrieval": "mistral",
            "general": "phi"
        }
        
        return routing_map.get(task_type, "phi")
    
    def build_prompt(
        self,
        message: str,
        context: Dict[str, Any],
        is_internal: bool,
        user_role: str = None
    ) -> str:
        prompt_parts = []
        
        # System role
        if is_internal:
            prompt_parts.append("You are GainHub's internal CRM assistant. Provide concise, professional answers about business data.")
        else:
            prompt_parts.append("You are GainHub's AI assistant. Be helpful, friendly, and concise. Answer in 2-3 sentences unless more detail is requested.")
        
        # Add web search results if available
        if context.get("web_search"):
            prompt_parts.append(f"\nCurrent Information:\n{context['web_search']}")
        
        # Add Odoo data for internal users
        if is_internal and context.get("odoo_data"):
            odoo_info = []
            for key, value in context["odoo_data"].items():
                if value and not key.endswith("_note"):
                    odoo_info.append(f"{key}: {value}")
            if odoo_info:
                prompt_parts.append(f"\nOdoo Data:\n" + "\n".join(odoo_info))
        
        # Add knowledge base (company info)
        if context.get("knowledge_base") and len(context["knowledge_base"]) > 0:
            kb_texts = [doc.get("text", "")[:200] for doc in context["knowledge_base"][:2] if doc.get("text")]
            if kb_texts:
                prompt_parts.append(f"\nCompany Info:\n" + "\n".join(kb_texts))
        
        # User question
        prompt_parts.append(f"\nUser: {message}")
        
        # Instructions
        prompt_parts.append("\nInstructions:")
        prompt_parts.append("- Answer directly and concisely (2-3 sentences)")
        prompt_parts.append("- Use provided information")
        prompt_parts.append("- Be natural and conversational")
        prompt_parts.append("- Don't mention sources unless asked")
        prompt_parts.append("- Don't add disclaimers or notes")
        
        prompt_parts.append("\nAssistant:")
        
        return "\n".join(prompt_parts)
