from fastapi import APIRouter, Depends, HTTPException
from app.schemas.chat import ChatRequest, ChatResponse
from app.core.security import get_current_user
from app.core.config import settings
from app.services.llm_router import LLMRouter
from app.services.odoo_service import OdooService
from app.services.crm_service import CRMService
from app.services.rag_service import RAGService
from app.services.web_search_service import WebSearchService
import re

router = APIRouter()
llm_router = LLMRouter()
crm_service = CRMService()
rag_service = RAGService()
web_search = WebSearchService()

@router.post("/message", response_model=ChatResponse)
async def send_message(
    request: ChatRequest,
    current_user: dict = Depends(get_current_user)
):
    is_internal = current_user is not None
    user_role = current_user.get("role") if is_internal else None
    
    # Extract contact info from message if external user
    contact_captured = None
    lead_created = False
    
    if not is_internal:
        contact_captured = extract_contact(request.message)
        print(f"📧 Contact extraction result: {contact_captured}")
        
        if contact_captured:
            # Create lead in Odoo CRM
            try:
                print(f"💾 Attempting to create lead in Odoo...")
                result = await crm_service.create_lead(
                    contact_captured, 
                    request.message,
                    conversation_history=""
                )
                lead_created = result.get('success', False)
                
                if lead_created:
                    print(f"✅ Lead created successfully: {contact_captured}")
                else:
                    print(f"❌ Lead creation failed: {result}")
            except Exception as e:
                print(f"❌ Error creating lead: {e}")
                import traceback
                traceback.print_exc()
    
    # Determine context and permissions
    context = await build_context(request.message, is_internal, user_role)
    
    # Add contact capture info to context for LLM
    if contact_captured and lead_created:
        context["contact_captured"] = True
        context["contact_info"] = contact_captured
    
    # Route to appropriate LLM and get actual response
    response = await llm_router.route_and_execute(
        message=request.message,
        context=context,
        is_internal=is_internal,
        user_role=user_role
    )
    
    # Add simple thank you message if contact was captured
    if contact_captured and lead_created:
        thank_you = "\n\n✅ Thanks! We've received your contact information and will get back to you soon."
        response["message"] += thank_you
    
    return ChatResponse(
        message=response["message"],
        model_used=response["model"],
        contact_captured=contact_captured
    )

async def build_context(message: str, is_internal: bool, user_role: str = None):
    context = {"mode": "internal" if is_internal else "external"}
    
    # Check if we need to search the web for current information
    if settings.ENABLE_WEB_SEARCH and await web_search.should_search_web(message):
        print(f"🔍 Searching web for: {message}")
        web_results = await web_search.get_current_information(
            message, 
            settings.SERPER_API_KEY if settings.SERPER_API_KEY else None
        )
        
        if web_results.get("success"):
            context["web_search"] = web_results["results"]
            context["sources"] = web_results.get("sources", [])
            print(f"✅ Found {len(web_results.get('sources', []))} web sources")
    
    if is_internal:
        context["role"] = user_role
        context["odoo_access"] = True
        
        # Get relevant data from Odoo based on query
        try:
            odoo_service = OdooService()
            context["odoo_data"] = await odoo_service.search_relevant_data(message, user_role)
        except:
            context["odoo_data"] = {}
    else:
        context["odoo_access"] = False
    
    # Get relevant documents from RAG (company knowledge base)
    try:
        kb_results = await rag_service.retrieve(message, top_k=3)
        if kb_results:
            context["knowledge_base"] = kb_results
    except:
        context["knowledge_base"] = []
    
    return context

def extract_contact(message: str):
    """Extract contact information (email, phone, name) from message"""
    
    # Email pattern
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    
    # Phone patterns (various formats)
    phone_patterns = [
        r'\+?\d{1,3}[-.\s]?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}',  # +1-555-123-4567, (555) 123-4567
        r'\b\d{10,15}\b',  # 5551234567, 15551234567
        r'\+\d{1,3}\s?\d{6,14}',  # +1 5551234567
    ]
    
    # Name patterns (when user introduces themselves)
    name_patterns = [
        r"my name is ([A-Z][a-z]+(?: [A-Z][a-z]+)*)",
        r"i'm ([A-Z][a-z]+(?: [A-Z][a-z]+)*)",
        r"i am ([A-Z][a-z]+(?: [A-Z][a-z]+)*)",
        r"this is ([A-Z][a-z]+(?: [A-Z][a-z]+)*)",
        r"call me ([A-Z][a-z]+(?: [A-Z][a-z]+)*)",
    ]
    
    # Extract email
    email_match = re.search(email_pattern, message)
    email = email_match.group(0) if email_match else None
    
    # Extract phone
    phone = None
    for pattern in phone_patterns:
        phone_match = re.search(pattern, message)
        if phone_match:
            phone = phone_match.group(0)
            # Clean up phone number
            phone = re.sub(r'[^\d+]', '', phone)
            break
    
    # Extract name
    name = None
    for pattern in name_patterns:
        name_match = re.search(pattern, message, re.IGNORECASE)
        if name_match:
            name = name_match.group(1).title()
            break
    
    # Return contact info if any field is found
    if email or phone or name:
        return {
            "email": email,
            "phone": phone,
            "name": name
        }
    
    return None
