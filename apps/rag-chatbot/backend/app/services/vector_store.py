from collections import defaultdict


class InMemoryVectorStore:
    def __init__(self) -> None:
        self._chunks: dict[str, list[dict]] = defaultdict(list)

    def add_chunks(self, document_id: str, filename: str, chunks: list[str]) -> None:
        for idx, chunk in enumerate(chunks):
            self._chunks[document_id].append(
                {"id": f"{document_id}:{idx}", "filename": filename, "text": chunk}
            )

    def query(self, question: str, top_k: int = 4) -> list[dict]:
        keywords = {w.lower() for w in question.split() if len(w) > 2}
        scored = []
        for doc_chunks in self._chunks.values():
            for chunk in doc_chunks:
                score = sum(1 for word in keywords if word in chunk["text"].lower())
                scored.append((score, chunk))
        scored.sort(key=lambda item: item[0], reverse=True)
        return [item[1] for item in scored[:top_k] if item[0] >= 0]

    def delete_document(self, document_id: str) -> None:
        self._chunks.pop(document_id, None)


store = InMemoryVectorStore()
