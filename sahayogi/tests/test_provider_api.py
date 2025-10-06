from fastapi.testclient import TestClient
from app.main import app
import time

client = TestClient(app)

def test_provider_crud():
    # create
    provider_id = f"P{int(time.time())}_test"
    r = client.post("/provider/add", data={
        "id": provider_id, "name": "ABC", "type": "Vendor", "contact_person": "John", "email": "john@example.com"
    })
    assert r.status_code == 200
    # get
    r = client.get(f"/providers/{provider_id}")
    assert r.status_code == 200
    # update
    r = client.post("/provider/update", data={"id": provider_id, "name": "ABC Ltd"})
    assert r.status_code == 200
    # delete confirm false
    r = client.post("/provider/delete", data={"id": provider_id})
    assert r.status_code == 200
    # delete confirm true
    r = client.post("/provider/delete", data={"id": provider_id, "confirm": "true"})
    assert r.status_code == 200
