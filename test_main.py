import os
import tempfile

os.environ["DB_PATH"] = os.path.join(tempfile.mkdtemp(), "test.db")

from fastapi.testclient import TestClient
from main import app, control_chart

api = TestClient(app)


def test_add_client_and_task():
    c = api.post("/clients", json={"name": "Acme", "industry": "IT"}).json()
    r = api.post("/tasks", json={"client_id": c["id"], "title": "Audit", "estimated": 10, "actual": 12})
    assert r.status_code == 201
    assert api.get("/analytics").json()["tasks"][0]["variance"] == 20


def test_unknown_client():
    r = api.post("/tasks", json={"client_id": 999, "title": "X", "estimated": 1, "actual": 1})
    assert r.status_code == 404


def test_control_chart():
    assert control_chart([10, 10, 10]) == {"mean": 10, "ucl": 10, "lcl": 10}
    assert control_chart([5]) is None
