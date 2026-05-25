from sqlalchemy.orm import Session
from app.models.lead import Lead
from app.services.odoo_service import OdooService
from typing import Dict, Optional
import re

class CRMService:
    def __init__(self):
        self.odoo_service = OdooService()
    
    async def create_lead_in_odoo(self, contact_info: Dict, message: str, conversation_history: str = "") -> Optional[int]:
        """Create a lead/opportunity in Odoo CRM"""
        
        # Extract name from contact info or message
        name = contact_info.get('name')
        if not name:
            name = self._extract_name_from_message(message)
        
        # Build lead title
        if name:
            lead_title = f"Web Inquiry - {name}"
        elif contact_info.get('email'):
            lead_title = f"Web Inquiry - {contact_info.get('email')}"
        else:
            lead_title = f"Web Inquiry - {contact_info.get('phone', 'Unknown')}"
        
        # Prepare lead data for Odoo
        lead_data = {
            'name': lead_title,
            'type': 'lead',  # Start as lead, can be converted to opportunity
            'description': self._build_description(message, conversation_history, contact_info)
        }
        
        # Add contact information
        if contact_info.get('email'):
            lead_data['email_from'] = contact_info['email']
        
        if contact_info.get('phone'):
            lead_data['phone'] = contact_info['phone']
        
        if name:
            lead_data['contact_name'] = name
        
        # Add source
        lead_data['source_id'] = False  # Can be configured to track "Website Chat"
        
        try:
            # Create lead in Odoo CRM
            lead_id = await self.odoo_service.create_record('crm.lead', lead_data, 'system')
            print(f"✅ Created lead in Odoo CRM: ID {lead_id}")
            return lead_id
        except Exception as e:
            print(f"❌ Error creating lead in Odoo: {e}")
            return None
    
    async def create_lead(self, contact_info: Dict, message: str, conversation_history: str = ""):
        """Create lead in both local DB and Odoo CRM"""
        
        # Create in Odoo CRM
        odoo_lead_id = await self.create_lead_in_odoo(contact_info, message, conversation_history)
        
        return {
            'odoo_lead_id': odoo_lead_id,
            'success': odoo_lead_id is not None
        }
    
    def _extract_name_from_message(self, message: str) -> Optional[str]:
        """Try to extract a name from the message"""
        
        # Common patterns for name introduction
        patterns = [
            r"my name is ([A-Z][a-z]+(?: [A-Z][a-z]+)*)",
            r"i'm ([A-Z][a-z]+(?: [A-Z][a-z]+)*)",
            r"i am ([A-Z][a-z]+(?: [A-Z][a-z]+)*)",
            r"this is ([A-Z][a-z]+(?: [A-Z][a-z]+)*)",
            r"call me ([A-Z][a-z]+(?: [A-Z][a-z]+)*)",
        ]
        
        for pattern in patterns:
            match = re.search(pattern, message, re.IGNORECASE)
            if match:
                return match.group(1).title()
        
        return None
    
    def _build_description(self, message: str, conversation_history: str, contact_info: Dict) -> str:
        """Build a detailed description for the lead"""
        
        description = "=== Web Chat Inquiry ===\n\n"
        
        # Add initial message
        description += f"Initial Message:\n{message}\n\n"
        
        # Add conversation history if available
        if conversation_history:
            description += f"Conversation:\n{conversation_history}\n\n"
        
        # Add contact details
        description += "Contact Information:\n"
        if contact_info.get('name'):
            description += f"- Name: {contact_info['name']}\n"
        if contact_info.get('email'):
            description += f"- Email: {contact_info['email']}\n"
        if contact_info.get('phone'):
            description += f"- Phone: {contact_info['phone']}\n"
        
        description += f"\nSource: Website Chatbot"
        
        return description
