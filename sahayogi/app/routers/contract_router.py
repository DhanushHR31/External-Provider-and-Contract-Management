from fastapi import APIRouter, Depends, HTTPException, Request, Form, UploadFile, File, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
import logging
import os
from typing import Optional, Dict, Any
from pathlib import Path
from uuid import uuid4
from datetime import datetime
from ..dependencies import get_db
from ..schemas.contract_schema import (
    ContractCreate,
    ContractUpdate,
    ContractOut,
    FreelanceContractManageRequest,
    FreelanceContractManageResponse
)
from ..crud import contract_crud, provider_crud

# Setup logging
logger = logging.getLogger(__name__)
router = APIRouter()
templates = Jinja2Templates(directory=os.path.join(os.path.dirname(__file__), "../templates"))

# Helper function for standard response
def create_response(success: bool, data: Any = None, message: str = None) -> Dict[str, Any]:
    return {
        "success": success,
        "data": data,
        "message": message
    }

async def _save_terms_upload(upload: UploadFile) -> str:
    """Validate and persist uploaded file."""
    allowed_ext = {".pdf", ".doc", ".docx", ".txt", ".rtf", ".odt"}
    max_bytes = 10 * 1024 * 1024  # 10 MB

    if not upload.filename:
        raise ValueError("File has no filename")

    suffix = Path(upload.filename).suffix.lower()
    if suffix not in allowed_ext:
        raise ValueError(f"Unsupported file type: {suffix}")

    content = await upload.read()
    if len(content) > max_bytes:
        raise ValueError(f"File too large. Max {max_bytes//1024//1024}MB")

    upload_dir = Path(os.path.join(os.path.dirname(__file__), "../static/uploads"))
    upload_dir.mkdir(parents=True, exist_ok=True)
    safe_name = f"{uuid4()}{suffix}"
    dest = upload_dir / safe_name
    
    with dest.open("wb") as f:
        f.write(content)
        
    return f"/static/uploads/{safe_name}"

async def _handle_file_upload(terms_input_mode: str, terms_file: Optional[UploadFile], terms_document_url: Optional[str]) -> Optional[str]:
    """Helper to handle file uploads consistently"""
    try:
        if terms_input_mode != "file" or not terms_file:
            return terms_document_url
        return await _save_terms_upload(terms_file)
    except Exception as e:
        logger.error(f"File upload error: {str(e)}")
        raise ValueError(f"File upload failed: {str(e)}")

# API: JSON CRUD
@router.post("/contracts", response_model=ContractOut)
async def add_contract(payload: ContractCreate, db: Session = Depends(get_db)):
    try:
        obj = contract_crud.create_contract(db, payload)
        logger.info(f"Contract created successfully: {obj.id}")
        return obj
    except ValueError as e:
        logger.error(f"Validation error creating contract: {str(e)}")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"Error creating contract: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal server error")

@router.get("/contracts/{contract_id}", response_model=ContractOut)
def get_contract(contract_id: str, db: Session = Depends(get_db)):
    obj = contract_crud.get_contract(db, contract_id)
    if not obj:
        raise HTTPException(404, "Contract not found")
    return obj

@router.put("/contracts/{contract_id}", response_model=Dict[str, Any])
async def update_contract(contract_id: str, payload: ContractUpdate, db: Session = Depends(get_db)):
    try:
        if not contract_crud.get_contract(db, contract_id):
            raise HTTPException(status_code=404, detail="Contract not found")
            
        before, after = contract_crud.update_contract(db, contract_id, payload)
        logger.info(f"Contract {contract_id} updated successfully")
        return create_response(
            success=True,
            data={
                "before": ContractOut.model_validate(before),
                "after": ContractOut.model_validate(after)
            },
            message="Contract updated successfully"
        )
    except ValueError as e:
        logger.error(f"Validation error updating contract: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error updating contract: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.delete("/contracts/{contract_id}")
def delete_contract(contract_id: str, confirm: bool = False, db: Session = Depends(get_db)):
    obj = contract_crud.get_contract(db, contract_id)
    if not obj:
        raise HTTPException(404, "Contract not found")
    if not confirm:
        return {"message": "Confirmation required to delete", "contract": ContractOut.model_validate(obj)}
    deleted = contract_crud.delete_contract(db, contract_id)
    return {"message": f"Contract {contract_id} deleted", "deleted_contract": ContractOut.model_validate(deleted)}


@router.post("/freelance/manage", response_model=FreelanceContractManageResponse)
def manage_freelance_contract(payload: FreelanceContractManageRequest, db: Session = Depends(get_db)):
    try:
        obj, created = contract_crud.manage_freelance_contract(db, payload)
        return FreelanceContractManageResponse(
            id=obj.id,
            provider_id=obj.provider_id,
            start_date=obj.start_date,
            end_date=obj.end_date,
            terms_document_url=obj.terms_document_url,
            managed=True,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

# HTML UI: /providerContract
@router.get("/providerContract", response_class=HTMLResponse)
def contract_ui(request: Request, db: Session = Depends(get_db)):
    contracts = contract_crud.list_contracts(db)
    providers = provider_crud.list_providers(db)
    return templates.TemplateResponse("contract_form.html", {"request": request, "contracts": contracts, "providers": providers})

@router.post("/providerContract/add", response_class=HTMLResponse)
async def contract_add_ui(
    request: Request,
    id: str = Form(...),
    provider_id: str = Form(...),
    start_date: str = Form(...),
    end_date: str = Form(...),
    terms_input_mode: str = Form("url"),
    terms_document_url: Optional[str] = Form(None),
    terms_file: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
):
    try:
        final_terms_url = terms_document_url
        if terms_input_mode == "file" and terms_file:
            try:
                final_terms_url = await _save_terms_upload(terms_file)
            except ValueError as e:
                raise ValueError(f"File upload failed: {str(e)}")

        contract = contract_crud.create_contract(db, ContractCreate(
            id=id,
            provider_id=provider_id,
            start_date=start_date,
            end_date=end_date,
            terms_document_url=final_terms_url
        ))
        logger.info(f"Contract {id} added via UI")
        return templates.TemplateResponse(
            "contract_form.html",
            {
                "request": request,
                "contracts": contract_crud.list_contracts(db),
                "providers": provider_crud.list_providers(db),
                "message": f"Contract {id} added successfully",
                "success": True
            }
        )
    except ValueError as e:
        logger.warning(f"Validation error: {str(e)}")
        return templates.TemplateResponse(
            "contract_form.html",
            {
                "request": request,
                "contracts": contract_crud.list_contracts(db),
                "providers": provider_crud.list_providers(db),
                "error": str(e)
            },
            status_code=400
        )
    except Exception as e:
        logger.error(f"Error: {str(e)}")
        return templates.TemplateResponse(
            "contract_form.html",
            {
                "request": request,
                "contracts": contract_crud.list_contracts(db),
                "providers": provider_crud.list_providers(db),
                "error": "Internal server error occurred"
            },
            status_code=500
        )

@router.post("/providerContract/update", response_class=HTMLResponse)
async def contract_update_ui(
    request: Request,
    id: str = Form(...),
    provider_id: str | None = Form(None),
    start_date: str | None = Form(None),
    end_date: str | None = Form(None),
    terms_input_mode: str = Form("url"),
    terms_document_url: str | None = Form(None),
    terms_file: UploadFile | None = File(None),
    db: Session = Depends(get_db),
):
    try:
        final_terms_url = await _handle_file_upload(terms_input_mode, terms_file, terms_document_url)
        
        before, after = contract_crud.update_contract(
            db, 
            id, 
            ContractUpdate(
                provider_id=provider_id,
                start_date=start_date,
                end_date=end_date,
                terms_document_url=final_terms_url
            )
        )
        logger.info(f"Contract {id} updated successfully")
        return templates.TemplateResponse(
            "contract_form.html",
            {
                "request": request,
                "contracts": contract_crud.list_contracts(db),
                "providers": provider_crud.list_providers(db),
                "message": f"Contract {id} updated successfully",
                "success": True,
                "before": ContractOut.model_validate(before),
                "after": ContractOut.model_validate(after)
            }
        )
    except ValueError as e:
        logger.warning(f"Validation error: {str(e)}")
        return templates.TemplateResponse(
            "contract_form.html",
            {
                "request": request,
                "contracts": contract_crud.list_contracts(db),
                "providers": provider_crud.list_providers(db),
                "error": str(e)
            },
            status_code=400
        )
    except Exception as e:
        logger.error(f"Error: {str(e)}")
        return templates.TemplateResponse(
            "contract_form.html",
            {
                "request": request,
                "contracts": contract_crud.list_contracts(db),
                "providers": provider_crud.list_providers(db),
                "error": "Internal server error occurred"
            },
            status_code=500
        )

@router.post("/providerContract/delete", response_class=HTMLResponse)
def contract_delete_ui(
    request: Request,
    id: str = Form(...),
    confirm: bool = Form(False),
    db: Session = Depends(get_db),
):
    if not confirm:
        obj = contract_crud.get_contract(db, id)
        msg = "Please confirm deletion."
        contracts = contract_crud.list_contracts(db)
        providers = provider_crud.list_providers(db)
        return templates.TemplateResponse("contract_form.html", {"request": request, "contracts": contracts, "providers": providers, "message": msg, "to_delete": obj})
    try:
        contract_crud.delete_contract(db, id)
        msg = f"Contract {id} deleted"
    except Exception as e:
        msg = f"Error: {e}"
    contracts = contract_crud.list_contracts(db)
    providers = provider_crud.list_providers(db)
    return templates.TemplateResponse("contract_form.html", {"request": request, "contracts": contracts, "providers": providers, "message": msg})


@router.get("/expiring-contracts", response_class=HTMLResponse)
async def view_expiring_contracts(
    request: Request, 
    days: int = 30,
    db: Session = Depends(get_db)
):
    try:
        # Get all contracts and filter in memory for expiring ones
        contracts = contract_crud.list_contracts(db)
        today = datetime.now().date()
        
        expiring_contracts = []
        for contract in contracts:
            end_date = datetime.strptime(contract.end_date, "%Y-%m-%d").date()
            remaining_days = (end_date - today).days
            if 0 <= remaining_days <= days:
                provider = provider_crud.get_provider(db, contract.provider_id)
                expiring_contracts.append({
                    "contract": contract,
                    "provider": provider,
                    "remaining_days": remaining_days
                })
        
        # Sort by remaining days
        expiring_contracts.sort(key=lambda x: x["remaining_days"])
        
        return templates.TemplateResponse(
            "expiring_contracts.html",
            {
                "request": request,
                "expiring_contracts": expiring_contracts,
                "days_threshold": days,
                "total_count": len(expiring_contracts)
            }
        )
    except Exception as e:
        logger.error(f"Error fetching expiring contracts: {str(e)}")
        return templates.TemplateResponse(
            "expiring_contracts.html",
            {
                "request": request,
                "error": "Error loading expiring contracts",
                "expiring_contracts": [],
                "days_threshold": days,
                "total_count": 0
            },
            status_code=500
        )


@router.get("/search", response_class=HTMLResponse)
async def search_contracts_and_providers(
    request: Request,
    query: str = "",
    db: Session = Depends(get_db)
):
    try:
        results = {
            "providers": [],
            "contracts": [],
            "query": query
        }
        
        if query:
            # Search providers
            providers = provider_crud.search_providers(db, query)
            for provider in providers:
                provider_contracts = contract_crud.get_provider_contracts(db, provider.id)
                results["providers"].append({
                    "provider": provider,
                    "contracts": provider_contracts
                })
            
            # Search contracts
            contracts = contract_crud.search_contracts(db, query)
            for contract in contracts:
                provider = provider_crud.get_provider(db, contract.provider_id)
                if provider:
                    results["contracts"].append({
                        "contract": contract,
                        "provider": provider
                    })

        return templates.TemplateResponse(
            "search_results.html",
            {
                "request": request,
                **results,
                "total_providers": len(results["providers"]),
                "total_contracts": len(results["contracts"])
            }
        )
    except Exception as e:
        logger.error(f"Search error: {str(e)}")
        return templates.TemplateResponse(
            "search_results.html",
            {
                "request": request,
                "error": "Search failed",
                "query": query
            },
            status_code=500
        )


@router.get("/dashboard", response_class=HTMLResponse)
async def dashboard_view(request: Request, db: Session = Depends(get_db)):
    try:
        stats = {
            "providers": provider_crud.list_providers(db),
            "contracts": contract_crud.list_contracts(db),
            "expiring_soon": []
        }
        
        # Get expiring contracts
        today = datetime.now().date()
        for contract in stats["contracts"]:
            end_date = datetime.strptime(contract.end_date, "%Y-%m-%d").date()
            remaining_days = (end_date - today).days
            if 0 <= remaining_days <= 30:
                provider = provider_crud.get_provider(db, contract.provider_id)
                stats["expiring_soon"].append({
                    "contract": contract,
                    "provider": provider,
                    "remaining_days": remaining_days
                })
        
        return templates.TemplateResponse(
            "dashboard.html",
            {
                "request": request,
                **stats,
                "total_providers": len(stats["providers"]),
                "total_contracts": len(stats["contracts"]),
                "total_expiring": len(stats["expiring_soon"])
            }
        )
    except Exception as e:
        logger.error(f"Dashboard error: {str(e)}")
        return templates.TemplateResponse(
            "dashboard.html",
            {
                "request": request,
                "error": "Error loading dashboard"
            },
            status_code=500
        )

@router.post("/clear-database")
async def clear_database(
    request: Request,
    confirm: bool = Form(False),
    db: Session = Depends(get_db)
):
    try:
        if not confirm:
            return templates.TemplateResponse(
                "dashboard.html",
                {
                    "request": request,
                    "show_confirm_clear": True,
                    "message": "Please confirm database clear operation"
                }
            )
        
        # Clear all contracts first (due to foreign key constraints)
        db.query(contract_crud.ProviderContract).delete()
        # Clear all providers
        db.query(provider_crud.Provider).delete()
        db.commit()
        
        return RedirectResponse(
            url="/dashboard",
            status_code=status.HTTP_303_SEE_OTHER,
            headers={"X-Message": "Database cleared successfully"}
        )
    except Exception as e:
        logger.error(f"Database clear error: {str(e)}")
        return templates.TemplateResponse(
            "dashboard.html",
            {
                "request": request,
                "error": "Failed to clear database"
            },
            status_code=500
        )


@router.get("/info", response_class=HTMLResponse)
async def info_view(request: Request, db: Session = Depends(get_db)):
    try:
        # Gather all information
        info = {
            "providers": provider_crud.list_providers(db),
            "contracts": contract_crud.list_contracts(db),
            "stats": {
                "total_providers": 0,
                "total_contracts": 0,
                "active_contracts": 0,
                "expired_contracts": 0,
                "expiring_soon": 0
            },
            "provider_details": []
        }
        
        today = datetime.now().date()
        
        # Calculate stats and organize provider details
        for provider in info["providers"]:
            provider_contracts = [c for c in info["contracts"] if c.provider_id == provider.id]
            active_contracts = []
            expired_contracts = []
            expiring_soon = []
            
            for contract in provider_contracts:
                end_date = datetime.strptime(contract.end_date, "%Y-%m-%d").date()
                remaining_days = (end_date - today).days
                
                if remaining_days < 0:
                    expired_contracts.append(contract)
                    info["stats"]["expired_contracts"] += 1
                else:
                    active_contracts.append(contract)
                    info["stats"]["active_contracts"] += 1
                    if remaining_days <= 30:
                        expiring_soon.append({
                            "contract": contract,
                            "days": remaining_days
                        })
                        info["stats"]["expiring_soon"] += 1
            
            info["provider_details"].append({
                "provider": provider,
                "active_contracts": active_contracts,
                "expired_contracts": expired_contracts,
                "expiring_soon": expiring_soon
            })
        
        info["stats"]["total_providers"] = len(info["providers"])
        info["stats"]["total_contracts"] = len(info["contracts"])
        
        return templates.TemplateResponse(
            "info_page.html",
            {
                "request": request,
                **info
            }
        )
    except Exception as e:
        logger.error(f"Info page error: {str(e)}")
        return templates.TemplateResponse(
            "info_page.html",
            {
                "request": request,
                "error": "Error loading information"
            },
            status_code=500
        )
