from fastapi import APIRouter, HTTPException
from app.services.ollama_client import OllamaClient
from app.core.config import settings

router = APIRouter()
ollama = OllamaClient(settings.OLLAMA_URL)

@router.get("/list")
async def list_models():
    """List all available Ollama models"""
    try:
        result = await ollama.list_models()
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/pull/{model_name}")
async def pull_model(model_name: str):
    """Pull a specific model from Ollama registry"""
    try:
        result = await ollama.pull_model(model_name)
        return {"status": "success", "model": model_name, "result": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/status")
async def ollama_status():
    """Check Ollama server status"""
    try:
        models = await ollama.list_models()
        return {
            "status": "connected",
            "url": settings.OLLAMA_URL,
            "models_count": len(models.get("models", []))
        }
    except Exception as e:
        return {
            "status": "disconnected",
            "url": settings.OLLAMA_URL,
            "error": str(e)
        }
