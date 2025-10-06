from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from .routers.provider_router import router as provider_router
from .routers.contract_router import router as contract_router
from .routers.search_router import router as search_router
from .core.database import init_db, SessionLocal
from .crud import provider_crud, contract_crud
from .services.alert_service import contracts_expiring_within
from datetime import datetime
import os

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    init_db()
    print("Database initialized successfully!")
    yield
    # Shutdown
    pass

app = FastAPI(title="Sahayogi - External Provider Agent", lifespan=lifespan)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory=os.path.join(os.path.dirname(__file__), "static")), name="static")
templates = Jinja2Templates(directory=os.path.join(os.path.dirname(__file__), "templates"))

# Routers
app.include_router(provider_router, prefix="")
app.include_router(contract_router, prefix="")
app.include_router(search_router, prefix="")


@app.get("/")
async def home(request: Request):
    db = SessionLocal()
    try:
        providers = provider_crud.list_providers(db)
        contracts = contract_crud.list_contracts(db)

        # Stats
        today = datetime.utcnow().date()
        def parse_date(date_str: str):
            try:
                return datetime.strptime(date_str, "%Y-%m-%d").date()
            except Exception:
                return None

        active_contracts = 0
        for c in contracts:
            end = parse_date(c.end_date)
            start = parse_date(c.start_date)
            if end and end >= today and (start is None or start <= today):
                active_contracts += 1

        stats = {
            "total_providers": len(providers),
            "total_contracts": len(contracts),
            "expiring_contracts": len(contracts_expiring_within(db, days=30)),
            "vendor_count": len([p for p in providers if (p.type or "").lower() == "vendor"]),
            "service_provider_count": len([p for p in providers if (p.type or "").lower() == "service provider"]),
            "active_contracts": active_contracts,
        }

        # Recent items (simple latest 5 by id/string order as fallback)
        recent_providers = providers[-5:]
        recent_contracts = contracts[-5:]
        expiring = contracts_expiring_within(db, days=30)

        context = {
            "request": request,
            "page": "home",
            "stats": stats,
            "recent_providers": recent_providers,
            "recent_contracts": recent_contracts,
            "expiring_contracts": expiring,
        }
        return templates.TemplateResponse("base.html", context)
    finally:
        db.close()
