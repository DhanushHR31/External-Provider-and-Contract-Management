from pydantic import BaseModel, Field
from typing import Optional

class ContractBase(BaseModel):
    provider_id: str
    start_date: str  # ISO date string
    end_date: str
    terms_document_url: Optional[str] = None

class ContractCreate(ContractBase):
    id: str = Field(..., min_length=1)

class ContractUpdate(BaseModel):
    provider_id: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    terms_document_url: Optional[str] = None

class ContractOut(ContractBase):
    id: str
    class Config:
        from_attributes = True


# FreelanceServiceManagementAPI request/response
class FreelanceContractManageRequest(BaseModel):
    provider_id: str
    # Minimal terms for now; can be expanded as needed
    start_date: str
    end_date: str
    terms_document_url: Optional[str] = None

class FreelanceContractManageResponse(ContractOut):
    managed: bool
