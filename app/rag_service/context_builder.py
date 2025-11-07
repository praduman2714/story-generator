def build_context(docs):
    """Construct a story-ready context from multiple retrieved documents."""
    context_parts = []
    for i, doc in enumerate(docs, 1):
        part = f"[{i}] Source: {doc['source']}\nURL: {doc['url']}\nText: {doc['text']}\n"
        context_parts.append(part)
    return "\n---\n".join(context_parts)
