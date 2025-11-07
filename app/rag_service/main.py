from .retriver import retrieve_similar_docs
from .reranker import rerank_and_filter
from .context_builder import build_context
from .llm_orchestrator import generate_story

def run_biomedical_story_pipeline(query: str):
    print(f"🔍 Query: {query}")

    # Step 1: Retrieve
    docs = retrieve_similar_docs(query)
    print(f"📄 Retrieved {len(docs)} docs from Milvus")

    # Step 2: Rerank & Filter
    top_docs = rerank_and_filter(docs)
    print(f"✅ Selected {len(top_docs)} top docs after reranking")

    # Step 3: Build Context
    context = build_context(top_docs)

    # Step 4: Generate Story
    story = generate_story(query, context)
    print("🧠 Story Generated Successfully!\n")
    return story

