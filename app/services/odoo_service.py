import xmlrpc.client
from typing import List, Dict, Any
from app.core.config import settings

class OdooService:
    def __init__(self, username=None, password=None):
        self.url = settings.ODOO_URL
        self.db = settings.ODOO_DB
        # Allow custom credentials for Odoo user login
        self.username = username or settings.ODOO_USERNAME
        self.password = password or settings.ODOO_PASSWORD
        self.uid = None
        self.models = None
        
        # Debug: Print actual URL being used
        print(f"[DEBUG] OdooService initialized with URL: {self.url}")
        print(f"[DEBUG] Database: {self.db}")
        
    def authenticate(self):
        if self.uid:
            return self.uid
            
        common = xmlrpc.client.ServerProxy(f'{self.url}/xmlrpc/2/common')
        self.uid = common.authenticate(self.db, self.username, self.password, {})
        self.models = xmlrpc.client.ServerProxy(f'{self.url}/xmlrpc/2/object')
        return self.uid
    
    def authenticate_odoo_user(self, email: str, password: str) -> Dict[str, Any]:
        """Authenticate a user directly with Odoo credentials"""
        try:
            # Clean the URL - remove trailing slashes and any paths
            clean_url = self.url.rstrip('/')
            
            print(f"🔐 Attempting Odoo authentication for: {email}")
            print(f"   Original URL: {self.url}")
            print(f"   Clean URL: {clean_url}")
            print(f"   DB: {self.db}")
            
            # Use clean URL for XML-RPC endpoints
            common_url = f'{clean_url}/xmlrpc/2/common'
            models_url = f'{clean_url}/xmlrpc/2/object'
            
            print(f"   Common endpoint: {common_url}")
            print(f"   Models endpoint: {models_url}")
            
            common = xmlrpc.client.ServerProxy(common_url)
            uid = common.authenticate(self.db, email, password, {})
            
            print(f"   Odoo UID: {uid}")
            
            if not uid:
                print(f"❌ Odoo authentication failed: Invalid credentials")
                return {"success": False, "error": "Invalid Odoo credentials"}
            
            # Get user details from Odoo
            models = xmlrpc.client.ServerProxy(models_url)
            user_data = models.execute_kw(
                self.db, uid, password,
                'res.users', 'read',
                [uid],
                {'fields': ['name', 'email', 'login']}
            )
            
            print(f"   User data: {user_data}")
            
            if user_data and len(user_data) > 0:
                result = {
                    "success": True,
                    "uid": uid,
                    "name": user_data[0].get('name'),
                    "email": user_data[0].get('login'),
                    "role": "employee"  # All Odoo users are employees
                }
                print(f"✅ Odoo authentication successful: {result}")
                return result
            else:
                print(f"❌ Could not fetch user data from Odoo")
                return {"success": False, "error": "Could not fetch user data"}
                
        except xmlrpc.client.ProtocolError as e:
            error_msg = f"Odoo Protocol Error: {e.errcode} {e.errmsg}"
            print(f"❌ {error_msg}")
            print(f"   URL that failed: {e.url}")
            print(f"   Headers: {e.headers}")
            return {"success": False, "error": error_msg}
        except xmlrpc.client.Fault as e:
            error_msg = f"Odoo Fault: {e.faultString}"
            print(f"❌ {error_msg}")
            return {"success": False, "error": error_msg}
        except Exception as e:
            error_msg = f"Odoo Exception: {str(e)}"
            print(f"❌ {error_msg}")
            import traceback
            traceback.print_exc()
            return {"success": False, "error": error_msg}
    
    async def search_relevant_data(self, query: str, user_role: str) -> Dict[str, Any]:
        self.authenticate()
        
        query_lower = query.lower()
        results = {}
        
        # CRM Pipeline / Opportunities
        if any(keyword in query_lower for keyword in ["pipeline", "opportunity", "opportunities", "lead", "leads", "crm", "deal", "deals"]):
            results["opportunities"] = self.search_opportunities(query)
        
        # Contacts/Partners
        if any(keyword in query_lower for keyword in ["customer", "contact", "client", "partner", "show", "list", "who"]):
            results["contacts"] = self.search_contacts(query)
        
        # Sales Orders
        if any(keyword in query_lower for keyword in ["order", "sale", "quotation", "quote"]):
            try:
                results["orders"] = self.search_orders(query, user_role)
            except Exception as e:
                results["orders_note"] = f"Sales module not installed: {e}"
        
        # Products
        if any(keyword in query_lower for keyword in ["product", "inventory", "stock", "item"]):
            try:
                results["products"] = self.search_products(query)
            except Exception as e:
                results["products_note"] = f"Products module not installed: {e}"
        
        # Invoices
        if any(keyword in query_lower for keyword in ["invoice", "bill", "payment"]):
            try:
                results["invoices"] = self.search_invoices(query, user_role)
            except Exception as e:
                results["invoices_note"] = f"Invoicing module not installed: {e}"
        
        # Activities/Tasks
        if any(keyword in query_lower for keyword in ["activity", "activities", "task", "tasks", "todo"]):
            results["activities"] = self.search_activities(query)
        
        return results
    
    def search_contacts(self, query: str, limit: int = 10) -> List[Dict]:
        try:
            # Search all partners (contacts) - don't filter by customer_rank
            # as it may not be set in basic Odoo instances
            contact_ids = self.models.execute_kw(
                self.db, self.uid, self.password,
                'res.partner', 'search',
                [[]],  # Empty domain = all records
                {'limit': limit, 'order': 'id desc'}
            )
            
            if not contact_ids:
                return []
            
            contacts = self.models.execute_kw(
                self.db, self.uid, self.password,
                'res.partner', 'read',
                [contact_ids],
                {'fields': ['name', 'email', 'phone', 'city', 'country_id', 'company_name']}
            )
            
            return contacts
        except Exception as e:
            print(f"Error fetching contacts: {e}")
            return []
    
    def search_opportunities(self, query: str, limit: int = 20) -> List[Dict]:
        """Search CRM opportunities/leads in the pipeline"""
        try:
            # Search for opportunities (crm.lead model)
            opp_ids = self.models.execute_kw(
                self.db, self.uid, self.password,
                'crm.lead', 'search',
                [[]],  # All opportunities
                {'limit': limit, 'order': 'date_deadline desc, priority desc'}
            )
            
            if not opp_ids:
                return []
            
            opportunities = self.models.execute_kw(
                self.db, self.uid, self.password,
                'crm.lead', 'read',
                [opp_ids],
                {'fields': [
                    'name', 'partner_id', 'partner_name', 'email_from', 'phone',
                    'expected_revenue', 'probability', 'stage_id', 'user_id',
                    'date_deadline', 'priority', 'type', 'description'
                ]}
            )
            
            return opportunities
        except Exception as e:
            print(f"Error fetching opportunities: {e}")
            return []
    
    def search_activities(self, query: str, limit: int = 20) -> List[Dict]:
        """Search activities/tasks"""
        try:
            activity_ids = self.models.execute_kw(
                self.db, self.uid, self.password,
                'mail.activity', 'search',
                [[]],
                {'limit': limit, 'order': 'date_deadline asc'}
            )
            
            if not activity_ids:
                return []
            
            activities = self.models.execute_kw(
                self.db, self.uid, self.password,
                'mail.activity', 'read',
                [activity_ids],
                {'fields': ['summary', 'date_deadline', 'user_id', 'res_model', 'res_name']}
            )
            
            return activities
        except Exception as e:
            print(f"Error fetching activities: {e}")
            return []
    
    def search_orders(self, query: str, user_role: str, limit: int = 10) -> List[Dict]:
        try:
            order_ids = self.models.execute_kw(
                self.db, self.uid, self.password,
                'sale.order', 'search',
                [[]],
                {'limit': limit, 'order': 'date_order desc'}
            )
            
            orders = self.models.execute_kw(
                self.db, self.uid, self.password,
                'sale.order', 'read',
                [order_ids],
                {'fields': ['name', 'partner_id', 'amount_total', 'state']}
            )
            
            return orders
        except Exception as e:
            return []
    
    def search_products(self, query: str, limit: int = 10) -> List[Dict]:
        try:
            product_ids = self.models.execute_kw(
                self.db, self.uid, self.password,
                'product.product', 'search',
                [[]],
                {'limit': limit}
            )
            
            products = self.models.execute_kw(
                self.db, self.uid, self.password,
                'product.product', 'read',
                [product_ids],
                {'fields': ['name', 'list_price', 'qty_available']}
            )
            
            return products
        except Exception as e:
            return []
    
    def search_invoices(self, query: str, user_role: str, limit: int = 10) -> List[Dict]:
        try:
            invoice_ids = self.models.execute_kw(
                self.db, self.uid, self.password,
                'account.move', 'search',
                [[['move_type', '=', 'out_invoice']]],
                {'limit': limit}
            )
            
            invoices = self.models.execute_kw(
                self.db, self.uid, self.password,
                'account.move', 'read',
                [invoice_ids],
                {'fields': ['name', 'partner_id', 'amount_total', 'state']}
            )
            
            return invoices
        except Exception as e:
            return []
    
    async def create_record(self, model: str, data: Dict, user_role: str) -> int:
        self.authenticate()
        
        record_id = self.models.execute_kw(
            self.db, self.uid, self.password,
            model, 'create',
            [data]
        )
        
        return record_id
    
    async def update_record(self, model: str, record_id: int, data: Dict, user_role: str) -> bool:
        self.authenticate()
        
        result = self.models.execute_kw(
            self.db, self.uid, self.password,
            model, 'write',
            [[record_id], data]
        )
        
        return result
    
    async def create_opportunity(self, data: Dict) -> int:
        """Create a new CRM opportunity/lead"""
        self.authenticate()
        
        opportunity_data = {
            'name': data.get('name'),
            'partner_name': data.get('partner_name'),
            'email_from': data.get('email'),
            'phone': data.get('phone'),
            'expected_revenue': data.get('expected_revenue', 0),
            'description': data.get('description', ''),
            'type': 'opportunity'  # or 'lead'
        }
        
        # Remove None values
        opportunity_data = {k: v for k, v in opportunity_data.items() if v is not None}
        
        opp_id = self.models.execute_kw(
            self.db, self.uid, self.password,
            'crm.lead', 'create',
            [opportunity_data]
        )
        
        return opp_id
    
    async def update_opportunity_stage(self, opp_id: int, stage_name: str) -> bool:
        """Move opportunity to a different stage in the pipeline"""
        self.authenticate()
        
        # Find stage by name
        stage_ids = self.models.execute_kw(
            self.db, self.uid, self.password,
            'crm.stage', 'search',
            [[['name', 'ilike', stage_name]]],
            {'limit': 1}
        )
        
        if not stage_ids:
            return False
        
        result = self.models.execute_kw(
            self.db, self.uid, self.password,
            'crm.lead', 'write',
            [[opp_id], {'stage_id': stage_ids[0]}]
        )
        
        return result
    
    def get_pipeline_stages(self) -> List[Dict]:
        """Get all CRM pipeline stages"""
        try:
            self.authenticate()
            
            stage_ids = self.models.execute_kw(
                self.db, self.uid, self.password,
                'crm.stage', 'search',
                [[]],
                {'order': 'sequence'}
            )
            
            if not stage_ids:
                return []
            
            stages = self.models.execute_kw(
                self.db, self.uid, self.password,
                'crm.stage', 'read',
                [stage_ids],
                {'fields': ['name', 'sequence', 'fold']}
            )
            
            return stages
        except Exception as e:
            print(f"Error fetching pipeline stages: {e}")
            return []
