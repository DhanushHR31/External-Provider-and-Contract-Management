from fastapi import APIRouter, Depends, Request, Query
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
import os
from ..dependencies import get_db
from ..services.search_service import global_search
from ..crud import provider_crud, contract_crud

router = APIRouter()
templates = Jinja2Templates(directory=os.path.join(os.path.dirname(__file__), "../templates"))

@router.get("/search1", response_class=HTMLResponse)
def search_page(request: Request, q: str | None = Query(default=None), db: Session = Depends(get_db)):
    results = {"providers": [], "contracts": []}
    if q:
        results = global_search(db, q)
    return templates.TemplateResponse("search.html", {"request": request, "q": q or "", "results": results})

@router.get("/providers", response_model=list)
def list_providers_api(db: Session = Depends(get_db)):
    return [{
        "id": p.id, "name": p.name, "type": p.type, "contact_person": p.contact_person, "email": p.email
    } for p in provider_crud.list_providers(db)]

@router.get("/contracts", response_model=list)
def list_contracts_api(db: Session = Depends(get_db)):
    return [{
        "id": c.id, "provider_id": c.provider_id, "start_date": c.start_date, "end_date": c.end_date, "terms_document_url": c.terms_document_url
    } for c in contract_crud.list_contracts(db)]
