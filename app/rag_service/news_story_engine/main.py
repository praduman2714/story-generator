from app.rag_service.news_story_engine.retriver import retrieve_similar_news
from app.schemas.news_request import NewsRequest
from .context_builder import build_news_context
from ..llm_orchestrator import generate_llm_response
from .prompt_template import background_story_prompt, context_story_prompt


def run_news_story_pipeline(query: str, req: NewsRequest):
    print(f"🗞️ Generating news story for topic: '{query}'")

    # Step 1: Retrieve from Milvus
    docs = retrieve_similar_news(query, req.fromDate, req.toDate)
    print(f"📄 Retrieved {len(docs)} related news items from Milvus.")

    if not docs:
        return "⚠️ No news articles found for this topic."

    final_story = ""
    story_type = req.storyType.lower()  # ensure lowercase for consistency

    # Generate Background Story (Phase 1)
    if story_type in ["both", "background"]:
        print("✍️ Generating background story...")
        phase1_prompt = background_story_prompt(query)
        background_story = generate_llm_response(phase1_prompt)
        final_story += f"**Background**\n{background_story.strip()}\n\n"

    # Generate Context-Grounded Story (Phase 2)
    if story_type in ["both", "context"]:
        print("📚 Generating context-grounded story...")
        context_json = build_news_context(docs)
        print(f"🧩 Context JSON length (chars): {len(context_json):,}")
        phase2_prompt = context_story_prompt(query, context_json)
        context_story = generate_llm_response(phase2_prompt)
        final_story += f"**Recent Developments**\n{context_story.strip()}"

    # Merge with title
    if final_story:
        final_story = f"📰 **Story Title:** {query.title()}\n\n{final_story}"

    print("✅ Story generation completed.")
    return final_story