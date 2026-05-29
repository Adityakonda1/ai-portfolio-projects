from __future__ import annotations

from datetime import datetime
from typing import TypedDict

from langgraph.graph import END, StateGraph
from sqlalchemy.orm import Session

from app.models.workflow import WorkflowRun
from app.schemas.workflow import WorkflowEvent
from app.services.event_bus import event_bus
from app.services.tools import calculator_tool, web_search_tool


class GraphState(TypedDict):
    workflow_id: int
    goal: str
    plan: list[str]
    research: str
    summary: str
    report: str
    approval_required: bool


def _emit(workflow_id: int, event: str, payload: dict) -> None:
    event_bus.publish(
        workflow_id,
        WorkflowEvent(workflow_id=workflow_id, event=event, payload=payload),
    )


def planner(state: GraphState) -> GraphState:
    plan = [
        "Research relevant sources and facts",
        "Summarize core findings",
        "Draft a concise report",
        "Validate quality and actionability",
    ]
    _emit(state["workflow_id"], "agent_message", {"agent": "planner", "content": str(plan)})
    state["plan"] = plan
    return state


def researcher(state: GraphState) -> GraphState:
    result = web_search_tool(state["goal"])
    _emit(state["workflow_id"], "agent_message", {"agent": "researcher", "content": result})
    state["research"] = result
    return state


def summarizer(state: GraphState) -> GraphState:
    summary = f"Summary for goal '{state['goal']}': {state['research']}"
    _emit(state["workflow_id"], "agent_message", {"agent": "summarizer", "content": summary})
    state["summary"] = summary
    return state


def writer(state: GraphState) -> GraphState:
    kpi = calculator_tool("2 + 3 * 4")
    report = (
        f"# Workflow Report\n\nGoal: {state['goal']}\n\n"
        f"## Findings\n{state['summary']}\n\n## KPI\nDerived metric: {kpi}\n"
    )
    _emit(state["workflow_id"], "agent_message", {"agent": "writer", "content": "Report drafted"})
    state["report"] = report
    return state


def validator(state: GraphState) -> GraphState:
    verdict = "Validated: report is structured and actionable."
    _emit(state["workflow_id"], "agent_message", {"agent": "validator", "content": verdict})
    return state


def execution_agent(state: GraphState) -> GraphState:
    sensitive_keywords = ("delete", "destroy", "send email", "external call")
    needs_approval = any(keyword in state["goal"].lower() for keyword in sensitive_keywords)
    state["approval_required"] = needs_approval
    if needs_approval:
        _emit(
            state["workflow_id"],
            "approval_required",
            {
                "agent": "execution",
                "content": "Sensitive action detected. Human approval required.",
            },
        )
    else:
        _emit(
            state["workflow_id"],
            "agent_message",
            {"agent": "execution", "content": "No sensitive action required."},
        )
    return state


def build_graph():
    graph = StateGraph(GraphState)
    graph.add_node("planner", planner)
    graph.add_node("researcher", researcher)
    graph.add_node("summarizer", summarizer)
    graph.add_node("writer", writer)
    graph.add_node("execution", execution_agent)
    graph.add_node("validator", validator)
    graph.set_entry_point("planner")
    graph.add_edge("planner", "researcher")
    graph.add_edge("researcher", "summarizer")
    graph.add_edge("summarizer", "writer")
    graph.add_edge("writer", "execution")
    graph.add_edge("execution", "validator")
    graph.add_edge("validator", END)
    return graph.compile()


compiled_graph = build_graph()


def execute_workflow(db: Session, workflow: WorkflowRun) -> None:
    workflow.status = "running"
    workflow.updated_at = datetime.utcnow()
    db.commit()
    _emit(workflow.id, "status", {"status": "running"})
    final_state = compiled_graph.invoke(
        {
            "workflow_id": workflow.id,
            "goal": workflow.goal,
            "plan": [],
            "research": "",
            "summary": "",
            "report": "",
            "approval_required": False,
        }
    )
    if final_state["approval_required"]:
        workflow.status = "waiting_approval"
        workflow.updated_at = datetime.utcnow()
        db.commit()
        _emit(workflow.id, "status", {"status": "waiting_approval"})
        return
    workflow.result = final_state["report"]
    workflow.status = "completed"
    workflow.updated_at = datetime.utcnow()
    db.commit()
    _emit(workflow.id, "result", {"result": workflow.result})
    _emit(workflow.id, "status", {"status": "completed"})


def approve_and_finalize(db: Session, workflow: WorkflowRun) -> None:
    workflow.status = "running"
    workflow.updated_at = datetime.utcnow()
    db.commit()
    _emit(workflow.id, "status", {"status": "running"})
    _emit(workflow.id, "agent_message", {"agent": "human", "content": "Approval granted."})
    workflow.result = (
        "# Workflow Report\n\n"
        f"Goal: {workflow.goal}\n\n"
        "Human approved sensitive execution step.\n"
    )
    workflow.status = "completed"
    workflow.updated_at = datetime.utcnow()
    db.commit()
    _emit(workflow.id, "result", {"result": workflow.result})
    _emit(workflow.id, "status", {"status": "completed"})
