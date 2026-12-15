
import os

from dotenv import load_dotenv
from pinecone import EmbedQuery, Pinecone


load_dotenv()

INDEX_NAME = os.getenv("PINECONE_INDEX_NAME", "bankflow")
NAMESPACE = "bank-policies"


def get_index():
    api_key = os.getenv("PINECONE_API_KEY")

    if not api_key:
        raise ValueError("PINECONE_API_KEY is missing from backend/.env")

    pc = Pinecone(api_key=api_key)
    return pc.index(name=INDEX_NAME)


def upsert_documents(chunks: list[dict]) -> int:
    if not chunks:
        return 0

    index = get_index()

    documents = [
        {
            "_id": chunk["policy_id"],
            "chunk_text": chunk["chunk_text"],
            "title": chunk["title"],
            "policy_id": chunk["policy_id"],
            "topic": chunk["topic"],
        }
        for chunk in chunks
    ]

    response = index.documents.upsert(
        namespace=NAMESPACE,
        documents=documents,
    )

    return len(documents)


def search_documents(query: str, top_k: int = 3) -> list[dict]:
    if not query or not query.strip():
        raise ValueError("Search query cannot be empty.")

    index = get_index()

    response = index.documents.search(
        namespace=NAMESPACE,
        top_k=top_k,
        score_by=[
            EmbedQuery(
                field="chunk_text",
                query=query,
            )
        ],
        include_fields=["chunk_text", "title", "policy_id", "topic"],
    )

    results = []

    for match in response.matches:
        results.append({
            "id": match.id,
            "score": match.score,
            "title": match.get("title"),
            "policy_id": match.get("policy_id"),
            "topic": match.get("topic"),
            "chunk_text": match.get("chunk_text"),
        })

    return results
