from fastapi import FastAPI
from app.routes import agents, jobs, results

app = FastAPI(
    title="Lab Orchestration Platform",
    description=(
        "REST API for orchestrating distributed software test agents "
        "across satellite ground system lab environments. "
        "Agents register their capabilities, jobs are assigned to matching "
        "agents, and results are collected and aggregated."
    ),
    version="1.0.0",
)

app.include_router(agents.router)
app.include_router(jobs.router)
app.include_router(results.router)


@app.get("/health")
def health():
    return {"status": "ok", "service": "lab-orchestration-platform"}