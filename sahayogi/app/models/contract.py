from sqlalchemy import String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from typing import Optional
from datetime import datetime, date
from ..core.database import Base

class ProviderContract(Base):
    __tablename__ = "provider_contracts"
    
    id: Mapped[str] = mapped_column(String(50), primary_key=True)
    provider_id: Mapped[str] = mapped_column(
        String(50), 
        ForeignKey("providers.id", ondelete="CASCADE"), 
        nullable=False
    )
    start_date: Mapped[str] = mapped_column(String(10), nullable=False)
    end_date: Mapped[str] = mapped_column(String(10), nullable=False)
    terms_document_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    def get_status(self) -> str:
        try:
            today = date.today()
            end = datetime.strptime(self.end_date, "%Y-%m-%d").date()
            return "expired" if today > end else "active"
        except (ValueError, TypeError):
            return "active"
