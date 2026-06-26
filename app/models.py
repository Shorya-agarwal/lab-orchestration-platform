from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from enum import Enum
import datetime


class AgentStatus(str, Enum):
    IDLE = "idle"
    BUSY = "busy"
    OFFLINE = "offline"


class JobStatus(str, Enum):
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class AgentRegisterRequest(BaseModel):
    agent_id: str
    capabilities: List[str]
    metadata: Optional[Dict[str, Any]] = {}


class Agent(BaseModel):
    agent_id: str
    capabilities: List[str]
    status: AgentStatus = AgentStatus.IDLE
    current_job: Optional[str] = None
    registered_at: str = ""
    metadata: Dict[str, Any] = {}


class TestJobRequest(BaseModel):
    job_id: str
    component: str
    test_type: str
    parameters: Dict[str, Any] = {}
    required_capabilities: Optional[List[str]] = []


class TestJob(BaseModel):
    job_id: str
    component: str
    test_type: str
    parameters: Dict[str, Any] = {}
    required_capabilities: List[str] = []
    status: JobStatus = JobStatus.QUEUED
    assigned_agent: Optional[str] = None
    submitted_at: str = ""
    started_at: Optional[str] = None
    completed_at: Optional[str] = None


class JobResult(BaseModel):
    job_id: str
    agent_id: str
    status: JobStatus
    output: Dict[str, Any] = {}
    error: Optional[str] = None
    completed_at: str = ""


class JobResultSubmit(BaseModel):
    agent_id: str
    status: JobStatus
    output: Dict[str, Any] = {}
    error: Optional[str] = None