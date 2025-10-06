from pydantic import BaseModel, EmailStr, constr, field_validator
from typing import Optional
import re

class ProviderBase(BaseModel):
    name: constr(min_length=2, strip_whitespace=True)
    type: constr(strip_whitespace=True)
    country_code: Optional[str] = "+91"
    phone_number: Optional[constr(pattern=r"^\d{10}$")] = None
    email: Optional[EmailStr] = None

class ProviderCreate(ProviderBase):
    id: constr(min_length=1, strip_whitespace=True)

class ProviderUpdate(BaseModel):
    name: Optional[constr(min_length=2, strip_whitespace=True)] = None
    type: Optional[constr(strip_whitespace=True)] = None
    country_code: Optional[str] = None
    phone_number: Optional[constr(pattern=r"^\d{10}$")] = None
    email: Optional[EmailStr] = None

    @field_validator("phone_number")
    @classmethod
    def validate_phone_number(cls, v: Optional[str]):
        if v is None or v == "":
            return v
        # Remove any spaces, dashes, or parentheses
        cleaned = re.sub(r'[\s\-\(\)]', '', v)
        # Check if it's exactly 10 digits
        if not re.match(r'^\d{10}$', cleaned):
            raise ValueError("Phone number must be exactly 10 digits")
        return cleaned

    @field_validator("country_code")
    @classmethod
    def validate_country_code(cls, v: Optional[str]):
        if v is None or v == "":
            return "+91"
        # Validate country code format (+ followed by 1-4 digits)
        if not re.match(r'^\+\d{1,4}$', v):
            raise ValueError("Country code must be in format +XXX (e.g., +91, +1)")
        return v

class ProviderOut(ProviderBase):
    id: str

    class Config:
        from_attributes = True

