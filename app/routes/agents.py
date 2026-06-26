from fastapi import APIRouter, HTTPException
from app.models import AgentRegisterRequest, Agent, AgentStatus
from app import state
import datetime

router = APIRouter(prefix="/agents", tags=["Agents"])


@router.post("/register", response_model=Agent)
def register_agent(request: AgentRegisterRequest):
    """Register a test agent with its capabilities."""
    agent = Agent(
        agent_id=request.agent_id,
        capabilities=request.capabilities,
        status=AgentStatus.IDLE,
        registered_at=datetime.datetime.utcnow().isoformat(),
        metadata=request.metadata or {},
    )
    state.agents[agent.agent_id] = agent
    return agent


@router.get("/", response_model=list[Agent])
def list_agents():
    """List all registered agents."""
    return list(state.agents.values())


@router.get("/{agent_id}", response_model=Agent)
def get_agent(agent_id: str):
    """Get a specific agent by ID."""
    if agent_id not in state.agents:
        raise HTTPException(status_code=404, detail="Agent not found")
    return state.agents[agent_id]


@router.put("/{agent_id}/heartbeat")
def agent_heartbeat(agent_id: str):
    """Agent sends a heartbeat to confirm it's online."""
    if agent_id not in state.agents:
        raise HTTPException(status_code=404, detail="Agent not found")
    return {"agent_id": agent_id, "status": state.agents[agent_id].status}


@router.delete("/{agent_id}")
def deregister_agent(agent_id: str):
    """Remove an agent from the platform."""
    if agent_id not in state.agents:
        raise HTTPException(status_code=404, detail="Agent not found")
    del state.agents[agent_id]
    return {"deregistered": agent_id}