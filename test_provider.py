import sys
sys.path.append('sahayogi')

from app.core.database import SessionLocal, SQLALCHEMY_DATABASE_URL
from app.crud.provider_crud import create_provider
from app.schemas.provider_schema import ProviderCreate

def test_add_provider():
    print(f"Database URL: {SQLALCHEMY_DATABASE_URL}")
    db = SessionLocal()
    try:
        provider_data = ProviderCreate(
            id="a",
            name="Test Provider",
            type="Vendor",
            country_code="+91",
            phone_number="1234567890",
            email="test@example.com"
        )
        provider = create_provider(db, provider_data)
        print(f"Provider added: {provider.id} - {provider.name}")
        # db.commit()  # already done in crud
    except Exception as e:
        print(f"Error: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    test_add_provider()
