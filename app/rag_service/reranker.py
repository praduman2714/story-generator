def rerank_and_filter(docs, top_k=50):
    """Rerank and filter retrieved docs."""
    if not docs:
        return []

    # Sort by similarity score (lower = better)
    sorted_docs = sorted(docs, key=lambda x: x["score"])
    top_docs = sorted_docs[:top_k]

    # Optional: remove near-duplicates or too-similar content
    unique_texts = []
    seen = set()
    for d in top_docs:
        if d["text"] not in seen:
            seen.add(d["text"])
            unique_texts.append(d)
    return unique_texts
