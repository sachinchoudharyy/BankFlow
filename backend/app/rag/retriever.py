
from app.rag.vector_store import search_documents


def retrieve_policies(query: str, top_k: int = 3) -> list[dict]:
    return search_documents(query=query, top_k=top_k)
