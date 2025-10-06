from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from ..models.contract import ProviderContract
from sqlalchemy import select

def contracts_expiring_within(db: Session, days: int = 30):
    today = datetime.utcnow().date()
    cutoff = today + timedelta(days=days)
    results = []
    for c in db.execute(select(ProviderContract)).scalars().all():
        try:
            end = datetime.strptime(c.end_date, "%Y-%m-%d").date()
        except ValueError:
            continue
        if today <= end <= cutoff:
            results.append(c)
    return results
