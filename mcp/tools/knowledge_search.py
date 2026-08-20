from services.rag_pipeline import RAGPipeline

rag = RAGPipeline()


async def search_knowledge_base(query: str, agent_id: int = None) -> str:
    try:
        results = rag.search(
            query=query,
            agent_id=str(agent_id) if agent_id else None,
            top_k=2
        )
        if not results:
            return "No matching documents found in knowledge base."
        return "\n\n".join(f"[Source: {hit['metadata'].get('filename', 'doc')}]: {hit['text']}" for hit in results)
    except Exception as e:
        return f"Error searching knowledge base: {e}"
