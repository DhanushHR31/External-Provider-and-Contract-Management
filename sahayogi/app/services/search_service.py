from sqlalchemy.orm import Session
from ..crud.provider_crud import search_providers
from ..crud.contract_crud import search_contracts

def global_search(db: Session, query: str):
    return {
        "providers": [p for p in search_providers(db, query)],
        "contracts": [c for c in search_contracts(db, query)]
    }
