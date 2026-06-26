from fastapi import APIRouter, HTTPException
from app.models import JobResultSubmit, JobResult, JobStatus, AgentStatus
from app import state
import datetime

router = APIRouter(prefix="/results", tags=["Results"])


@router.post("/{job_id}")
def submit_result(job_id: str, result: JobResultSubmit):
    """Agent submits the result of a completed job."""
    if job_id not in state.jobs:
        raise HTTPException(status_code=404, detail="Job not found")

    job = state.jobs[job_id]
    now = datetime.datetime.utcnow().isoformat()

    # Update job status
    job.status = result.status
    job.completed_at = now

    # Free up the agent
    if result.agent_id in state.agents:
        state.agents[result.agent_id].status = AgentStatus.IDLE
        state.agents[result.agent_id].current_job = None

    # Store result
    job_result = JobResult(
        job_id=job_id,
        agent_id=result.agent_id,
        status=result.status,
        output=result.output,
        error=result.error,
        completed_at=now,
    )
    state.results[job_id] = job_result
    return job_result


@router.get("/{job_id}", response_model=JobResult)
def get_result(job_id: str):
    """Get the result of a completed job."""
    if job_id not in state.results:
        raise HTTPException(status_code=404, detail="Result not found")
    return state.results[job_id]


@router.get("/", response_model=list[JobResult])
def list_results():
    """List all job results."""
    return list(state.results.values())


@router.get("/summary/stats")
def get_stats():
    """Aggregate statistics across all job results."""
    total = len(state.results)
    completed = sum(1 for r in state.results.values() if r.status == JobStatus.COMPLETED)
    failed = sum(1 for r in state.results.values() if r.status == JobStatus.FAILED)
    return {
        "total_jobs_processed": total,
        "completed": completed,
        "failed": failed,
        "success_rate": f"{(completed / total * 100):.1f}%" if total > 0 else "N/A",
        "active_agents": sum(1 for a in state.agents.values() if a.status != "offline"),
        "queued_jobs": sum(1 for j in state.jobs.values() if j.status == JobStatus.QUEUED),
    }