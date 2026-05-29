from app.services.parsers import chunk_text


def test_chunk_text_returns_chunks():
    text = "A" * 1500
    chunks = chunk_text(text, chunk_size=300, overlap=50)
    assert len(chunks) > 3
