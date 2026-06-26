from fastapi.testclient import TestClient
from app.main import app
from app import state

client = TestClient(app)


def setup_function():
    state.agents.clear()
    state.jobs.clear()
    state.results.clear()


def test_submit_job_queued_when_no_agents():
    resp = client.post("/jobs/submit", json={
        "job_id": "job-1",
        "component": "modem-sim",
        "test_type": "latency",
        "parameters": {"target_ms": 50}
    })
    assert resp.status_code == 200
    assert resp.json()["status"] == "queued"
    assert resp.json()["assigned_agent"] is None


def test_submit_job_assigned_when_agent_available():
    client.post("/agents/register", json={
        "agent_id": "agent-a",
        "capabilities": ["latency", "python"]
    })
    resp = client.post("/jobs/submit", json={
        "job_id": "job-2",
        "component": "modem-sim",
        "test_type": "latency",
        "parameters": {},
        "required_capabilities": ["latency"]
    })
    assert resp.status_code == 200
    assert resp.json()["status"] == "running"
    assert resp.json()["assigned_agent"] == "agent-a"


def test_get_job_status():
    client.post("/jobs/submit", json={
        "job_id": "job-3",
        "component": "rf-module",
        "test_type": "signal",
        "parameters": {}
    })
    resp = client.get("/jobs/job-3/status")
    assert resp.status_code == 200
    assert resp.json()["job_id"] == "job-3"


def test_duplicate_job_id():
    client.post("/jobs/submit", json={
        "job_id": "job-dup",
        "component": "rf-module",
        "test_type": "signal",
        "parameters": {}
    })
    resp = client.post("/jobs/submit", json={
        "job_id": "job-dup",
        "component": "rf-module",
        "test_type": "signal",
        "parameters": {}
    })
    assert resp.status_code == 409