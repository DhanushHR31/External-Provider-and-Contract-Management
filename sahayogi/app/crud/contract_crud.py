from sqlalchemy.orm import Session
from sqlalchemy import select
from uuid import uuid4
from datetime import datetime
from ..models.contract import ProviderContract
from ..models.provider import Provider
from ..schemas.contract_schema import ContractCreate, ContractUpdate, FreelanceContractManageRequest
from typing import Optional, Tuple
import logging

logger = logging.getLogger(__name__)

def create_contract(db: Session, data: ContractCreate) -> ProviderContract:
    if db.get(ProviderContract, data.id):
        raise ValueError(f"Contract with id {data.id} already exists")
    # Validate provider exists
    if not db.get(Provider, data.provider_id):
        raise ValueError(f"Provider {data.provider_id} does not exist")
    # Validate contract duration at least 1 week
    try:
        start = datetime.strptime(data.start_date, "%Y-%m-%d")
        end = datetime.strptime(data.end_date, "%Y-%m-%d")
        if (end - start).days < 7:  # 1 week minimum
            raise ValueError("Contract duration must be at least 1 week")
    except ValueError as e:
        if "time data" in str(e):
            raise ValueError("Invalid date format. Use YYYY-MM-DD")
        raise
    obj = ProviderContract(
        id=data.id,
        provider_id=data.provider_id,
        start_date=data.start_date,
        end_date=data.end_date,
        terms_document_url=data.terms_document_url,
    )
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj

def get_contract(db: Session, contract_id: str) -> Optional[ProviderContract]:
    return db.query(ProviderContract).filter(ProviderContract.id == contract_id).first()

def update_contract(db: Session, contract_id: str, contract: ContractUpdate) -> Optional[Tuple[ProviderContract, ProviderContract]]:
    try:
        db_contract = get_contract(db, contract_id)
        if not db_contract:
            return None
            
        before = ProviderContract(
            id=db_contract.id,
            provider_id=db_contract.provider_id,
            start_date=db_contract.start_date,
            end_date=db_contract.end_date,
            terms_document_url=db_contract.terms_document_url
        )

        # Update only provided fields
        if contract.provider_id is not None:
            db_contract.provider_id = contract.provider_id
        if contract.start_date is not None:
            db_contract.start_date = contract.start_date
        if contract.end_date is not None:
            db_contract.end_date = contract.end_date
        if contract.terms_document_url is not None:
            db_contract.terms_document_url = contract.terms_document_url

        db.commit()
        db.refresh(db_contract)
        return before, db_contract
    except Exception as e:
        db.rollback()
        logger.error(f"Error updating contract: {str(e)}")
        raise

def delete_contract(db: Session, contract_id: str) -> Optional[ProviderContract]:
    try:
        db_contract = get_contract(db, contract_id)
        if db_contract:
            db.delete(db_contract)
            db.commit()
        return db_contract
    except Exception as e:
        db.rollback()
        logger.error(f"Error deleting contract: {str(e)}")
        raise

def list_contracts(db: Session, skip: int = 0, limit: int = 100):
    return db.query(ProviderContract).offset(skip).limit(limit).all()

def search_contracts(db: Session, query: str) -> list[ProviderContract]:
    q = f"%{query.lower()}%"
    stmt = select(ProviderContract).where(
        (ProviderContract.id.ilike(q)) |
        (ProviderContract.provider_id.ilike(q)) |
        (ProviderContract.start_date.ilike(q)) |
        (ProviderContract.end_date.ilike(q)) |
        (ProviderContract.terms_document_url.ilike(q))
    )
    return list(db.execute(stmt).scalars().all())

def get_provider_contracts(db: Session, provider_id: str) -> list[ProviderContract]:
    return db.query(ProviderContract).filter(ProviderContract.provider_id == provider_id).all()


def get_latest_contract_for_provider(db: Session, provider_id: str) -> ProviderContract | None:
    stmt = select(ProviderContract).where(ProviderContract.provider_id == provider_id)
    contracts = list(db.execute(stmt).scalars().all())
    if not contracts:
        return None
    # Choose the one with the latest end_date as the current contract
    try:
        return sorted(contracts, key=lambda c: c.end_date)[-1]
    except Exception:
        return contracts[-1]


def manage_freelance_contract(db: Session, data: FreelanceContractManageRequest) -> tuple[ProviderContract, bool]:
    """
    Create or update a provider's freelance contract.
    Returns (contract, created_flag)
    """
    # Ensure provider exists
    from ..models.provider import Provider  # local import to avoid cycle
    if not db.get(Provider, data.provider_id):
        raise ValueError(f"Provider {data.provider_id} does not exist")

    # Validate contract duration at least 1 week
    try:
        start = datetime.strptime(data.start_date, "%Y-%m-%d")
        end = datetime.strptime(data.end_date, "%Y-%m-%d")
        if (end - start).days < 7:  # 1 week minimum
            raise ValueError("Contract duration must be at least 1 week")
    except ValueError as e:
        if "time data" in str(e):
            raise ValueError("Invalid date format. Use YYYY-MM-DD")
        raise

    existing = get_latest_contract_for_provider(db, data.provider_id)
    if existing is None:
        new_obj = ProviderContract(
            id=str(uuid4()),
            provider_id=data.provider_id,
            start_date=data.start_date,
            end_date=data.end_date,
            terms_document_url=data.terms_document_url,
        )
        db.add(new_obj)
        db.commit()
        db.refresh(new_obj)
        return new_obj, True

    # Update existing
    existing.start_date = data.start_date
    existing.end_date = data.end_date
    setattr(existing, 'terms_document_url', data.terms_document_url)
    db.commit()
    db.refresh(existing)
    return existing, False
