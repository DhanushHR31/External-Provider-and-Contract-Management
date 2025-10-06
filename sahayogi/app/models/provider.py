from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column
from typing import Optional
from ..core.database import Base

class Provider(Base):
    __tablename__ = "providers"
    
    id: Mapped[str] = mapped_column(String(50), primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    type: Mapped[str] = mapped_column(String(50), nullable=False)
    country_code: Mapped[Optional[str]] = mapped_column(String(10), nullable=True, default="+91")
    phone_number: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    email: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
