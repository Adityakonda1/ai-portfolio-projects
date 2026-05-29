from app.services.orchestrator import compiled_graph


def test_graph_generates_report():
    state = compiled_graph.invoke(
        {
            "workflow_id": 1,
            "goal": "Analyze AI agent trends",
            "plan": [],
            "research": "",
            "summary": "",
            "report": "",
        }
    )
    assert "Workflow Report" in state["report"]
