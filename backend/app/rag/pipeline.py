
from app.rag.document_loader import load_policies
from app.rag.chunking import create_policy_chunks
from app.rag.embeddings import prepare_embedding_text
from app.rag.vector_store import upsert_documents


def ingest_policies() -> None:
    policies = load_policies()
    chunks = create_policy_chunks(policies)

    # Prepare text for Pinecone's integrated embedding model.
    for chunk in chunks:
        chunk["chunk_text"] = prepare_embedding_text(chunk)

    count = upsert_documents(chunks)

    print(f"Policies loaded: {len(policies)}")
    print(f"Chunks created: {len(chunks)}")
    print(f"Documents uploaded to Pinecone: {count}")


if __name__ == "__main__":
    ingest_policies()
