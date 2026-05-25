from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.security import verify_password, create_access_token
from app.db.database import get_db
from app.models.user import User
from app.schemas.auth import LoginRequest, LoginResponse
from app.services.odoo_service import OdooService

router = APIRouter()

@router.post("/login", response_model=LoginResponse)
async def login(request: LoginRequest, db: Session = Depends(get_db)):
    print(f"🔐 Login attempt for: {request.email}")
    
    # Only use Odoo authentication (no local DB)
    try:
        odoo_service = OdooService()
        odoo_auth = odoo_service.authenticate_odoo_user(request.email, request.password)
        
        print(f"Odoo auth result: {odoo_auth}")
        
        if odoo_auth.get("success"):
            print(f"✅ Odoo authentication successful for: {request.email}")
            # Create JWT token for Odoo user
            access_token = create_access_token(
                data={
                    "sub": odoo_auth["email"],
                    "role": odoo_auth["role"],
                    "odoo_uid": odoo_auth["uid"],
                    "is_odoo_user": True
                }
            )
            
            return LoginResponse(
                access_token=access_token,
                token_type="bearer",
                user={
                    "email": odoo_auth["email"],
                    "role": odoo_auth["role"],
                    "name": odoo_auth["name"]
                }
            )
        else:
            print(f"❌ Odoo authentication failed: {odoo_auth.get('error', 'Unknown error')}")
            raise HTTPException(
                status_code=401, 
                detail=f"Odoo authentication failed: {odoo_auth.get('error', 'Invalid credentials')}"
            )
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Odoo authentication exception: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=401, detail="Authentication failed")
