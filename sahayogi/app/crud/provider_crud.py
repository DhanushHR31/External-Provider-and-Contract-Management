from sqlalchemy.orm import Session
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from typing import Optional, Tuple, List
from ..models.provider import Provider
from ..schemas.provider_schema import ProviderCreate, ProviderUpdate
import logging

logger = logging.getLogger(__name__)

def create_provider(db: Session, provider: ProviderCreate) -> Provider:
    try:
        db_provider = Provider(**provider.model_dump())
        db.add(db_provider)
        db.commit()
        db.refresh(db_provider)
        return db_provider
    except IntegrityError:
        db.rollback()
        raise ValueError(f"Provider with ID {provider.id} already exists")
    except Exception as e:
        db.rollback()
        logger.error(f"Error creating provider: {str(e)}")
        raise

def update_provider(db: Session, provider_id: str, provider: ProviderUpdate) -> Tuple[Provider, Provider]:
    try:
        db_provider = get_provider(db, provider_id)
        if not db_provider:
            raise ValueError(f"Provider {provider_id} not found")

        before = Provider(**{k: v for k, v in db_provider.__dict__.items() if not k.startswith('_')})
        
        update_data = provider.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            if value is not None:
                setattr(db_provider, field, value)

        db.commit()
        db.refresh(db_provider)
        return before, db_provider
    except Exception as e:
        db.rollback()
        logger.error(f"Error updating provider: {str(e)}")
        raise

def delete_provider(db: Session, provider_id: str) -> Optional[Provider]:
    try:
        provider = get_provider(db, provider_id)
        if not provider:
            raise ValueError(f"Provider {provider_id} not found")
        
        db.delete(provider)
        db.commit()
        return provider
    except Exception as e:
        db.rollback()
        logger.error(f"Error deleting provider: {str(e)}")
        raise

def get_provider(db: Session, provider_id: str) -> Optional[Provider]:
    return db.query(Provider).filter(Provider.id == provider_id).first()

def list_providers(db: Session, skip: int = 0, limit: int = 100) -> List[Provider]:
    return db.query(Provider).offset(skip).limit(limit).all()

def search_providers(db: Session, query: str) -> List[Provider]:
    """Search providers by any field"""
    q = f"%{query.lower()}%"
    stmt = select(Provider).where(
        (Provider.id.ilike(q)) |
        (Provider.name.ilike(q)) |
        (Provider.type.ilike(q)) |
        (Provider.country_code.ilike(q)) |
        (Provider.phone_number.ilike(q)) |
        (Provider.email.ilike(q))
    )
    return list(db.execute(stmt).scalars().all())
