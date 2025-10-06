from fastapi import APIRouter, Depends, HTTPException, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
import logging
import os
from typing import Optional, Dict, Any
from ..dependencies import get_db
from ..schemas.provider_schema import ProviderCreate, ProviderUpdate, ProviderOut
from ..crud import provider_crud

logger = logging.getLogger(__name__)
router = APIRouter()
templates = Jinja2Templates(directory=os.path.join(os.path.dirname(__file__), "../templates"))

def create_response(success: bool, data: Any = None, message: str = None) -> Dict[str, Any]:
    return {"success": success, "data": data, "message": message}

@router.get("/provider", response_class=HTMLResponse)
async def provider_ui(request: Request, db: Session = Depends(get_db)):
    providers = provider_crud.list_providers(db)
    return templates.TemplateResponse(
        "provider_form.html",
        {"request": request, "providers": providers}
    )

@router.get("/providers/{provider_id}")
async def get_provider(provider_id: str, db: Session = Depends(get_db)):
    provider = provider_crud.get_provider(db, provider_id)
    if not provider:
        raise HTTPException(status_code=404, detail="Provider not found")
    return ProviderOut.model_validate(provider)

@router.post("/provider/add", response_class=HTMLResponse)
async def provider_add_ui(
    request: Request,
    id: str = Form(...),
    name: str = Form(...),
    type: str = Form(...),
    country_code: str = Form("+91"),
    phone_number: Optional[str] = Form(None),
    email: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    try:
        # Server-side validation for id length
        if id is None or len(id.strip()) < 2:
            raise ValueError("Provider ID must be at least 2 characters long.")

        provider_data = ProviderCreate(
            id=id.strip(),
            name=name.strip(),
            type=type,
            country_code=country_code,
            phone_number=phone_number.strip() if phone_number else None,
            email=email.strip() if email else None
        )
        
        provider_crud.create_provider(db, provider_data)
        logger.info(f"Provider {id} added successfully")
        return templates.TemplateResponse(
            "provider_form.html",
            {
                "request": request,
                "providers": provider_crud.list_providers(db),
                "message": f"Provider {id} added successfully",
                "success": True
            }
        )
    except ValueError as e:
        logger.warning(f"Validation error: {str(e)}")
        return templates.TemplateResponse(
            "provider_form.html",
            {
                "request": request,
                "providers": provider_crud.list_providers(db),
                "error": str(e)
            },
            status_code=400
        )
    except Exception as e:
        logger.error(f"Error: {str(e)}")
        return templates.TemplateResponse(
            "provider_form.html",
            {
                "request": request,
                "providers": provider_crud.list_providers(db),
                "error": "Internal server error"
            },
            status_code=500
        )

@router.post("/provider/update", response_class=HTMLResponse)
async def provider_update_ui(
    request: Request,
    id: str = Form(...),
    name: Optional[str] = Form(None),
    type: Optional[str] = Form(None),
    country_code: Optional[str] = Form(None),
    phone_number: Optional[str] = Form(None),
    email: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    try:
        if not provider_crud.get_provider(db, id):
            raise ValueError(f"Provider {id} not found")
            
        update_data = ProviderUpdate(
            name=name.strip() if name else None,
            type=type.strip() if type else None,
            country_code=country_code.strip() if country_code else None,
            phone_number=phone_number.strip() if phone_number else None,
            email=email.strip() if email else None
        )
        
        before, after = provider_crud.update_provider(db, id, update_data)
        logger.info(f"Provider {id} updated successfully")
        return templates.TemplateResponse(
            "provider_form.html",
            {
                "request": request,
                "providers": provider_crud.list_providers(db),
                "message": f"Provider {id} updated successfully",
                "success": True,
                "before": ProviderOut.model_validate(before),
                "after": ProviderOut.model_validate(after)
            }
        )
    except ValueError as e:
        logger.warning(f"Validation error: {str(e)}")
        return templates.TemplateResponse(
            "provider_form.html",
            {
                "request": request,
                "providers": provider_crud.list_providers(db),
                "error": str(e)
            },
            status_code=400
        )
    except Exception as e:
        logger.error(f"Error: {str(e)}")
        return templates.TemplateResponse(
            "provider_form.html",
            {
                "request": request,
                "providers": provider_crud.list_providers(db),
                "error": "Internal server error"
            },
            status_code=500
        )

@router.post("/provider/delete", response_class=HTMLResponse)
async def provider_delete_ui(
    request: Request,
    id: str = Form(...),
    confirm: bool = Form(False),
    db: Session = Depends(get_db)
):
    try:
        obj = provider_crud.get_provider(db, id)
        if not obj:
            raise ValueError(f"Provider {id} not found")
            
        if not confirm:
            return templates.TemplateResponse(
                "provider_form.html",
                {
                    "request": request,
                    "providers": provider_crud.list_providers(db),
                    "message": "Please confirm deletion",
                    "to_delete": obj
                }
            )
        
        provider_crud.delete_provider(db, id)
        logger.info(f"Provider {id} deleted successfully")
        return templates.TemplateResponse(
            "provider_form.html",
            {
                "request": request,
                "providers": provider_crud.list_providers(db),
                "message": f"Provider {id} deleted successfully",
                "success": True
            }
        )
    except ValueError as e:
        logger.warning(f"Error deleting provider: {str(e)}")
        return templates.TemplateResponse(
            "provider_form.html",
            {
                "request": request,
                "providers": provider_crud.list_providers(db),
                "error": str(e)
            },
            status_code=400
        )
    except Exception as e:
        logger.error(f"Error: {str(e)}")
        return templates.TemplateResponse(
            "provider_form.html",
            {
                "request": request,
                "providers": provider_crud.list_providers(db),
                "error": "Internal server error"
            },
            status_code=500
        )
