from fastapi.testclient import TestClient
from app.main import app
from app import state

client = TestClient(app)


def setup_function():
    state.agents.clear()
    state.jobs.clear()
    state.results.clear()


def test_submit_and_get_result():
    client.post("/agents/register", json={
        "agent_id": "agent-r",
        "capabilities": ["python"]
    })
    client.post("/jobs/submit", json={
        "job_id": "job-r1",
        "component": "modem",
        "test_type": "throughput",
        "parameters": {}
    })
    resp = client.post("/results/job-r1", json={
        "agent_id": "agent-r",
        "status": "completed",
        "output": {"throughput_mbps": 120.5}
    })
    assert resp.status_code == 200
    assert resp.json()["status"] == "completed"

    resp2 = client.get("/results/job-r1")
    assert resp2.json()["output"]["throughput_mbps"] == 120.5


def test_stats_endpoint():
    resp = client.get("/results/summary/stats")
    assert resp.status_code == 200
    assert "total_jobs_processed" in resp.json()


def test_result_not_found():
    resp = client.get("/results/nonexistent-job")
    assert resp.status_code == 404