from fastapi import APIRouter, HTTPException
from app.models import TestJobRequest, TestJob, JobStatus, AgentStatus
from app import state
import datetime

router = APIRouter(prefix="/jobs", tags=["Jobs"])


def find_available_agent(required_capabilities: list[str]) -> str | None:
    """Find an idle agent that has all required capabilities."""
    for agent_id, agent in state.agents.items():
        if agent.status != AgentStatus.IDLE:
            continue
        if all(cap in agent.capabilities for cap in required_capabilities):
            return agent_id
    return None


@router.post("/submit", response_model=TestJob)
def submit_job(request: TestJobRequest):
    """Submit a test job. Assigns to an available agent if one exists."""
    if request.job_id in state.jobs:
        raise HTTPException(status_code=409, detail="Job ID already exists")

    job = TestJob(
        job_id=request.job_id,
        component=request.component,
        test_type=request.test_type,
        parameters=request.parameters,
        required_capabilities=request.required_capabilities or [],
        status=JobStatus.QUEUED,
        submitted_at=datetime.datetime.utcnow().isoformat(),
    )

    # Try to assign immediately
    agent_id = find_available_agent(job.required_capabilities)
    if agent_id:
        job.status = JobStatus.RUNNING
        job.assigned_agent = agent_id
        job.started_at = datetime.datetime.utcnow().isoformat()
        state.agents[agent_id].status = AgentStatus.BUSY
        state.agents[agent_id].current_job = job.job_id

    state.jobs[job.job_id] = job
    return job


@router.get("/", response_model=list[TestJob])
def list_jobs(status: str | None = None):
    """List all jobs, optionally filtered by status."""
    jobs = list(state.jobs.values())
    if status:
        jobs = [j for j in jobs if j.status == status]
    return jobs


@router.get("/{job_id}", response_model=TestJob)
def get_job(job_id: str):
    """Get a specific job by ID."""
    if job_id not in state.jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    return state.jobs[job_id]


@router.get("/{job_id}/status")
def get_job_status(job_id: str):
    """Poll the status of a specific job."""
    if job_id not in state.jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    job = state.jobs[job_id]
    return {
        "job_id": job_id,
        "status": job.status,
        "assigned_agent": job.assigned_agent,
        "submitted_at": job.submitted_at,
        "started_at": job.started_at,
        "completed_at": job.completed_at,
    }


@router.delete("/{job_id}/cancel")
def cancel_job(job_id: str):
    """Cancel a queued job."""
    if job_id not in state.jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    job = state.jobs[job_id]
    if job.status != JobStatus.QUEUED:
        raise HTTPException(status_code=400, detail="Only queued jobs can be cancelled")
    job.status = JobStatus.FAILED
    return {"cancelled": job_id}