import { FormEvent, useEffect, useState } from "react";

type DocumentMeta = { id: string; filename: string; status: string };
type Citation = { document_id: string; filename: string; snippet: string };

export function App() {
  const [docs, setDocs] = useState<DocumentMeta[]>([]);
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [citations, setCitations] = useState<Citation[]>([]);

  const loadDocs = async () => {
    const response = await fetch("http://localhost:8002/api/documents");
    setDocs(await response.json());
  };

  useEffect(() => {
    void loadDocs();
  }, []);

  const onUpload = async (event: FormEvent<HTMLInputElement>) => {
    const file = event.currentTarget.files?.[0];
    if (!file) return;
    const formData = new FormData();
    formData.append("file", file);
    await fetch("http://localhost:8002/api/documents/upload", { method: "POST", body: formData });
    await loadDocs();
  };

  const ask = async () => {
    const response = await fetch("http://localhost:8002/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question, session_id: "default" })
    });
    const body = await response.json();
    setAnswer(body.answer);
    setCitations(body.citations);
  };

  return (
    <main className="min-h-screen bg-slate-950 p-8 text-slate-100">
      <div className="mx-auto grid max-w-6xl gap-6 lg:grid-cols-3">
        <section className="rounded-xl border border-slate-800 bg-slate-900 p-5">
          <h1 className="text-xl font-semibold">Enterprise RAG Platform</h1>
          <p className="mt-1 text-sm text-slate-400">Upload docs and chat with citation-backed answers.</p>
          <input className="mt-4 block w-full text-sm" type="file" onChange={onUpload} />
          <div className="mt-4 space-y-2">
            {docs.map((doc) => (
              <div key={doc.id} className="rounded-md border border-slate-700 p-2 text-sm">
                {doc.filename} <span className="text-xs text-emerald-300">({doc.status})</span>
              </div>
            ))}
          </div>
        </section>
        <section className="rounded-xl border border-slate-800 bg-slate-900 p-5 lg:col-span-2">
          <h2 className="text-lg font-semibold">Chat Over Documents</h2>
          <div className="mt-3 flex gap-3">
            <input
              className="w-full rounded-md bg-slate-800 px-3 py-2"
              placeholder="What are the key risks in these reports?"
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
            />
            <button className="rounded-md bg-indigo-500 px-4 py-2" onClick={ask}>
              Ask
            </button>
          </div>
          <article className="mt-4 rounded-md border border-slate-700 p-4 text-sm whitespace-pre-wrap">{answer}</article>
          <h3 className="mt-4 text-sm font-semibold text-indigo-300">Citations</h3>
          <div className="mt-2 space-y-2">
            {citations.map((citation, idx) => (
              <div key={`${citation.document_id}-${idx}`} className="rounded-md border border-slate-700 p-3 text-xs">
                <div className="font-semibold">{citation.filename}</div>
                <div className="mt-1 text-slate-300">{citation.snippet}</div>
              </div>
            ))}
          </div>
        </section>
      </div>
    </main>
  );
}
