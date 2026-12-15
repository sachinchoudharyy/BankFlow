
"""
BankFlow uses Pinecone integrated embeddings.

Pinecone generates document embeddings during upsert
and query embeddings during semantic search.

Embedding model: llama-text-embed-v2
Dimension: 1024
"""


def prepare_embedding_text(chunk: dict) -> str:
    return chunk["chunk_text"]
