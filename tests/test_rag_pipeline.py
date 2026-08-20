from services.rag_pipeline import RAGPipeline


def test_chunk_text():
    rag = RAGPipeline()
    text = "A" * 1500
    chunks = rag.chunk_text(text, chunk_size=800, overlap=100)
    assert len(chunks) == 3
    assert len(chunks[0]) == 800
