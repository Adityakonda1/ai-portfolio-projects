import { useMemo, useState } from "react";

type AgentEvent = {
  agent?: string;
  content?: string;
  status?: string;
  result?: string;
};

export function App() {
  const [goal, setGoal] = useState("");
  const [workflowId, setWorkflowId] = useState<number | null>(null);
  const [events, setEvents] = useState<AgentEvent[]>([]);
  const [finalReport, setFinalReport] = useState("");
  const [status, setStatus] = useState("idle");

  const orderedAgents = useMemo(
    () => ["planner", "researcher", "summarizer", "writer", "validator"],
    []
  );

  const runWorkflow = async () => {
    setEvents([]);
    setFinalReport("");
    const response = await fetch("http://localhost:8001/api/workflows", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ goal })
    });
    const workflow = await response.json();
    setWorkflowId(workflow.id);

    const source = new EventSource(`http://localhost:8001/api/workflows/${workflow.id}/stream`);
    source.addEventListener("agent_message", (event) => {
      const parsed = JSON.parse((event as MessageEvent).data);
      setEvents((prev) => [...prev, parsed.payload]);
    });
    source.addEventListener("status", (event) => {
      const parsed = JSON.parse((event as MessageEvent).data);
      setStatus(parsed.payload.status);
      setEvents((prev) => [...prev, { status: parsed.payload.status }]);
    });
    source.addEventListener("result", (event) => {
      const parsed = JSON.parse((event as MessageEvent).data);
      setFinalReport(parsed.payload.result ?? "");
      source.close();
    });
  };

  const approve = async () => {
    if (!workflowId) return;
    await fetch(`http://localhost:8001/api/workflows/${workflowId}/approve`, { method: "POST" });
  };

  return (
    <main className="min-h-screen bg-slate-950 p-8 text-slate-100">
      <div className="mx-auto grid max-w-6xl gap-6 lg:grid-cols-3">
        <section className="rounded-xl border border-slate-800 bg-slate-900 p-5 lg:col-span-2">
          <h1 className="text-2xl font-bold">Multi-Agent AI Workflow System</h1>
          <p className="mt-2 text-sm text-slate-300">Submit a high-level objective and watch the agents collaborate.</p>
          <div className="mt-4 flex gap-3">
            <input
              className="w-full rounded-md bg-slate-800 px-3 py-2"
              placeholder="Research latest AI agent trends and create a report..."
              value={goal}
              onChange={(e) => setGoal(e.target.value)}
            />
            <button className="rounded-md bg-indigo-500 px-4 py-2 font-medium" onClick={runWorkflow}>
              Run
            </button>
          </div>
          <div className="mt-6 space-y-2">
            {events.map((event, idx) => (
              <div key={idx} className="rounded-md border border-slate-700 p-3 text-sm">
                <span className="font-semibold text-indigo-300">{event.agent || "system"}:</span>{" "}
                {event.content || event.status}
              </div>
            ))}
          </div>
          {finalReport && (
            <article className="mt-6 rounded-md border border-emerald-700 bg-emerald-950/30 p-4">
              <h2 className="font-semibold text-emerald-300">Final Report</h2>
              <pre className="mt-2 whitespace-pre-wrap text-sm text-slate-200">{finalReport}</pre>
            </article>
          )}
          {status === "waiting_approval" && (
            <div className="mt-4 rounded-md border border-amber-600 bg-amber-950/20 p-3">
              <p className="text-sm text-amber-200">Sensitive action detected. Approval required.</p>
              <button className="mt-2 rounded-md bg-amber-500 px-3 py-2 text-sm font-medium" onClick={approve}>
                Approve Execution
              </button>
            </div>
          )}
        </section>
        <section className="rounded-xl border border-slate-800 bg-slate-900 p-5">
          <h2 className="text-lg font-semibold">Workflow Visibility</h2>
          <p className="mt-1 text-xs text-slate-400">Workflow ID: {workflowId ?? "-"}</p>
          <div className="mt-4 space-y-2">
            {orderedAgents.map((agent) => (
              <div key={agent} className="rounded-md border border-slate-700 p-2 text-sm">
                {agent}
              </div>
            ))}
          </div>
        </section>
      </div>
    </main>
  );
}
