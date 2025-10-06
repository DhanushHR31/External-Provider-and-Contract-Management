# Sahayogi – External Provider Agent

FastAPI + SQLite app to manage external providers (Vendors / Service Providers) and their contracts, with a Bootstrap UI and REST APIs.

Important: Uses manual string IDs only (examples: `P001`, `C001`).

## Features
- CRUD for Providers and Contracts (manual IDs)
- Bootstrap-based UI pages: Providers, Contracts, Global Search, Home dashboard
- REST API with OpenAPI docs at `/docs`
- SQLite via SQLAlchemy ORM
- Dockerized for easy local runs

## Tech Stack
- Backend: FastAPI, SQLAlchemy, Pydantic
- Templating: Jinja2 + Bootstrap 5
- DB: SQLite (file `sahayogi.db` at repo root)
- Container: Docker, Docker Compose

## Project URLs (after starting)
- Home: `http://127.0.0.1:8000/`
- Providers UI: `http://127.0.0.1:8000/provider`
- Contracts UI: `http://127.0.0.1:8000/providerContract`
- Search UI: `http://127.0.0.1:8000/search1`
- API Docs (Swagger): `http://127.0.0.1:8000/docs`

## Quickstart (Local, no Docker)

Run these commands from the `sahayogi/` directory.

Windows PowerShell:
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

macOS/Linux (bash):
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Then open the URLs above.

## Docker (recommended)

Run these from the `sahayogi/` directory.

Build + start in watch mode (dev):
```powershell
docker compose build
docker compose up
```

Open: `http://localhost:8000`

Helpful Docker commands:
```powershell
# Follow logs
docker compose logs -f

# Open a shell inside the running container
docker compose exec -it api sh

# Stop and remove containers
docker compose down
```

Alternative (without compose):
```powershell
docker build -t sahayogi .
docker run --name sahayogi_api -p 8000:8000 --env-file .env -v ${PWD}:/app sahayogi
```

## Tests

From `sahayogi/` (with venv activated):
```powershell
python -m pytest -q
```

## Notes on IDs and Data
- Provider IDs and Contract IDs are manual strings (e.g., `P001`, `C001`).
- Deleting a Provider cascades to delete its Contracts.
- The database file `sahayogi.db` is created automatically on first run.

## Troubleshooting
- If PowerShell blocks the venv activation script, run: `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`
- If `Depends is not defined` appears, ensure you are on the latest code and restart Uvicorn.
- If you see Jinja template recursion, ensure `home.html` is included (not extended) by `base.html` (already configured).

## Directory of Interest
- App entry: `app/main.py`
- Routers: `app/routers/*`
- Templates: `app/templates/*`
- Static assets: `app/static/*`
- Models: `app/models/*`
- CRUD: `app/crud/*`
