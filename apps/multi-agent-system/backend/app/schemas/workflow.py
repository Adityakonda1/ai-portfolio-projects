from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class WorkflowCreate(BaseModel):
    goal: str = Field(..., min_length=10)
    context: dict[str, Any] = Field(default_factory=dict)


class AgentMessage(BaseModel):
    agent: str
    content: str
    step: int
    type: str = "info"


class WorkflowState(BaseModel):
    id: int
    goal: str
    status: str
    result: str
    created_at: datetime
    updated_at: datetime
    messages: list[AgentMessage] = Field(default_factory=list)


class WorkflowEvent(BaseModel):
    workflow_id: int
    event: str
    payload: dict[str, Any]
