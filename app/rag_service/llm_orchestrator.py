from langchain_ollama import OllamaLLM

from .prompt_template import biomedical_story_prompt
from .config import LLM_MODEL

llm = OllamaLLM(model=LLM_MODEL, temperature=0)

def generate_story(query: str, context: str):
    """Generate a story-like biomedical response."""
    prompt = biomedical_story_prompt(query, context)
    return llm.invoke(prompt)

# def generate_news_story(query: str, context: str):
#     """Generate a narrative news summary using the context."""
#     prompt = news_story_prompt(query, context)
#     return llm.invoke(prompt)

def generate_llm_response(prompt: list[dict]) -> str:
    """
    Generic LLM caller that handles a list of messages in the format:
    [
        {"role": "system", "content": "..."},
        {"role": "user", "content": "..."}
    ]
    """
    try:
        # Convert to a single prompt string for OllamaLLM (it expects plain text)
        formatted_prompt = "\n".join([f"{m['role'].upper()}: {m['content']}" for m in prompt])
        response = llm.invoke(formatted_prompt)
        return response.strip()
    except Exception as e:
        print(f"❌ Error during LLM generation: {e}")
        return f"⚠️ Error generating response: {e}"

async def generate_llm_response_async(prompt: list[dict]) -> str:
    """
    Async LLM caller for parallel story generation.
    """
    try:
        # Convert system + user prompt to plain text (Ollama style)
        formatted_prompt = "\n".join([f"{m['role'].upper()}: {m['content']}" for m in prompt])

        response = await llm.ainvoke(formatted_prompt)  # async call
        return response.strip()
    except Exception as e:
        print(f"❌ Async LLM error: {e}")
        return f"⚠️ Error generating response: {e}"
