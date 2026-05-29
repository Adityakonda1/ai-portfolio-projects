from queue import Empty
from threading import Thread

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.db import SessionLocal
from app.models.workflow import WorkflowRun
from app.schemas.workflow import WorkflowCreate, WorkflowState
from app.services.event_bus import event_bus
from app.services.orchestrator import approve_and_finalize, execute_workflow

router = APIRouter(prefix="/workflows", tags=["workflows"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("", response_model=WorkflowState)
def create_workflow(payload: WorkflowCreate, db: Session = Depends(get_db)):
    workflow = WorkflowRun(goal=payload.goal, status="queued")
    db.add(workflow)
    db.commit()
    db.refresh(workflow)

    def runner() -> None:
        local_db = SessionLocal()
        try:
            local_workflow = local_db.get(WorkflowRun, workflow.id)
            if local_workflow is not None:
                execute_workflow(local_db, local_workflow)
        finally:
            local_db.close()

    Thread(target=runner, daemon=True).start()
    return WorkflowState.model_validate({**workflow.__dict__, "messages": []})


@router.get("/{workflow_id}", response_model=WorkflowState)
def get_workflow(workflow_id: int, db: Session = Depends(get_db)):
    workflow = db.get(WorkflowRun, workflow_id)
    if workflow is None:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return WorkflowState.model_validate({**workflow.__dict__, "messages": []})


@router.get("/{workflow_id}/stream")
def stream_workflow(workflow_id: int):
    queue = event_bus.subscribe(workflow_id)

    def event_generator():
        while True:
            try:
                event = queue.get(timeout=30)
                yield f"event: {event.event}\n"
                yield f"data: {event.model_dump_json()}\n\n"
            except Empty:
                yield "event: heartbeat\ndata: {}\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")


@router.post("/{workflow_id}/approve")
def approve_workflow(workflow_id: int, db: Session = Depends(get_db)):
    workflow = db.get(WorkflowRun, workflow_id)
    if workflow is None:
        raise HTTPException(status_code=404, detail="Workflow not found")
    if workflow.status != "waiting_approval":
        raise HTTPException(status_code=400, detail="Workflow does not require approval")
    approve_and_finalize(db, workflow)
    return {"status": "approved"}
