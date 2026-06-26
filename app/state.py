from typing import Dict
from app.models import Agent, TestJob, JobResult

# In-memory state (production would use Redis or a DB)
agents: Dict[str, Agent] = {}
jobs: Dict[str, TestJob] = {}
results: Dict[str, JobResult] = {}