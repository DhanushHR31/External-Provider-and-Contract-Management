from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_contract_crud():
    # Create provider first
    client.post("/provider/add", data={"id": "P010", "name": "Prov", "type": "Vendor"})
    # create contract
    r = client.post("/contracts", json={
        "id": "C010", "provider_id": "P010", "start_date": "2025-01-01", "end_date": "2025-12-31"
    })
    assert r.status_code == 200
    # get
    r = client.get("/contracts/C010")
    assert r.status_code == 200
    # update
    r = client.put("/contracts/C010", json={"end_date": "2025-11-30"})
    assert r.status_code == 200
    # delete confirm false
    r = client.delete("/contracts/C010")
    assert r.status_code == 200
    # delete confirm true
    r = client.delete("/contracts/C010", params={"confirm": True})
    assert r.status_code == 200


def test_freelance_manage_api():
    # Ensure provider exists
    client.post("/provider/add", data={"id": "P020", "name": "Prov20", "type": "Vendor"})
    # Create new freelance contract
    r = client.post(
        "/freelance/manage",
        json={
            "provider_id": "P020",
            "start_date": "2025-01-01",
            "end_date": "2025-12-31",
            "terms_document_url": "http://example.com/terms.pdf",
        },
    )
    assert r.status_code == 200
    data = r.json()
    assert data["managed"] is True
    cid = data["id"]
    # Update same provider contract
    r = client.post(
        "/freelance/manage",
        json={
            "provider_id": "P020",
            "start_date": "2025-02-01",
            "end_date": "2025-12-15",
            "terms_document_url": "http://example.com/terms-v2.pdf",
        },
    )
    assert r.status_code == 200
    data2 = r.json()
    assert data2["id"] == cid  # upsert updates same record
    assert data2["start_date"] == "2025-02-01"
