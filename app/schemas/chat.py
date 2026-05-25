from pydantic import BaseModel, ConfigDict
from typing import Optional, Dict

class ChatRequest(BaseModel):
    message: str
    user_contact: Optional[Dict] = None

class ChatResponse(BaseModel):
    model_config = ConfigDict(protected_namespaces=())
    
    message: str
    model_used: str
    contact_captured: Optional[Dict] = None
