import os
import chromadb
from google import genai

from config import settings


class RAGPipeline:
    def __init__(self):
        self.chroma_client = chromadb.PersistentClient(path=str(settings.BASE_DIR / "chroma_data"))
        self.collection = self.chroma_client.get_or_create_collection(
            name="knowledge_base"
        )
        if settings.GEMINI_API_KEY:
            self.genai_client = genai.Client(api_key=settings.GEMINI_API_KEY)
        else:
            self.genai_client = None

    def chunk_text(self, text, chunk_size=800, overlap=100):
        chunks = []
        start = 0
        text_len = len(text)
        while start < text_len:
            end = min(start + chunk_size, text_len)
            chunks.append(text[start:end])
            start += chunk_size - overlap
        return chunks

    def generate_embedding(self, text):
        if not self.genai_client:
            import random
            return [random.uniform(-1, 1) for _ in range(768)]

        response = self.genai_client.models.embed_content(
            model="gemini-embedding-001",
            contents=text
        )
        return response.embeddings[0].values

    def ingest(self, text, doc_id, agent_id="global", metadata=None):
        chunks = self.chunk_text(text)
        ids = []
        embeddings = []
        documents = []
        metadatas = []

        for i, chunk in enumerate(chunks):
            chunk_id = f"{doc_id}_chunk_{i}"
            embedding = self.generate_embedding(chunk)

            ids.append(chunk_id)
            embeddings.append(embedding)
            documents.append(chunk)

            chunk_meta = {"doc_id": doc_id, "agent_id": agent_id, "chunk_index": i}
            if metadata:
                chunk_meta.update(metadata)
            metadatas.append(chunk_meta)

        if ids:
            self.collection.add(
                ids=ids,
                embeddings=embeddings,
                documents=documents,
                metadatas=metadatas
            )
        return len(chunks)

    def search(self, query, agent_id=None, top_k=3):
        query_embedding = self.generate_embedding(query)
        where_filter = None
        if agent_id:
            where_filter = {"agent_id": agent_id}

        kwargs = {
            "query_embeddings": [query_embedding],
            "n_results": top_k
        }
        if where_filter:
            kwargs["where"] = where_filter

        results = self.collection.query(**kwargs)

        hits = []
        if results and "documents" in results and results["documents"]:
            docs = results["documents"][0]
            metas = results["metadatas"][0]
            dists = results["distances"][0] if "distances" in results else [0.0] * len(docs)
            for doc, meta, dist in zip(docs, metas, dists):
                hits.append({
                    "text": doc,
                    "metadata": meta,
                    "distance": dist
                })
        return hits

    def delete_document(self, doc_id):
        self.collection.delete(where={"doc_id": doc_id})
