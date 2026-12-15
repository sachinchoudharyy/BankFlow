
def create_policy_chunks(policies: list[dict]) -> list[dict]:
    chunks = []

    for policy in policies:
        text = (
            f"Policy: {policy['title']}\n"
            f"Topic: {policy['topic']}\n"
            f"Policy details: {policy['content']}"
        )

        chunks.append({
            "policy_id": policy["policy_id"],
            "topic": policy["topic"],
            "title": policy["title"],
            "chunk_text": text,
        })

    return chunks
