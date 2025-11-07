"""
prompts.py — defines structured prompt templates for biomedical storytelling.
"""

def background_story_prompt(query: str) -> list[dict]:
    """
    Phase 1: Generate a rich, educational, narrative-style background story.
    Focuses on clarity, scientific accuracy, and immersive storytelling.
    """
    system_message = """
    You are a biomedical science journalist and educator.
    Your goal is to write a long-form, narrative-style explainer about a biomedical topic.
    Maintain scientific accuracy while keeping it engaging and immersive for a general audience.
    Avoid bullet points, tables, or overly technical jargon.
    Each sentence should flow naturally into the next, creating a continuous story.
    """

    user_prompt = f"""
    Write a long, continuous, evidence-based background story about **{query}**.

    Include the following elements woven naturally into the narrative:
    - Definition and overview of {query}
    - Biological mechanism or causative agent
    - Transmission or progression (if applicable)
    - Key symptoms and physiological effects
    - Diagnostic approaches and treatment options
    - Prevention or mitigation strategies
    - Historical context, global relevance, and social/environmental impact
    - Major research trends and scientific innovations

    Requirements:
    - Use smooth narrative transitions such as: “Over time”, “Meanwhile”, “As research evolved”, “By 2025”, “As a result…”
    - Write in **continuous paragraphs**, not bullet points or lists.
    - Make the story **educational, immersive, and scientifically accurate**.
    - Ensure readability: sentences should be fluent, engaging, and magazine-style.
    - End with a short reflective insight about the broader significance of the topic.
    """

    return [
        {"role": "system", "content": system_message.strip()},
        {"role": "user", "content": user_prompt.strip()},
    ]


def context_story_prompt(query: str, context_json: str) -> list[dict]:
    """
    Phase 2: Biomedical timeline story with contextual GEO / Omics support.
    Natural, non-hardcoded storytelling, minimum 300–500+ word depth.
    """
    system_message = f"""
    You are a biomedical journalist and science storyteller.
    You write deeply detailed, narrative-driven, fact-grounded timeline stories
    using ONLY the provided context. No assumptions, no hallucination.
    
    Your tone: scientific, narrative, explanatory, engaging.
    Audience: biomedical researchers, policy makers, public health experts.
    Goal: Show the evolution of knowledge around "{query}".
    """

    user_prompt = f"""
    Context below describes research, public health, and biomedical knowledge
    related to **{query}**.

    CONTEXT JSON:
    {context_json}

    ---
    ✅ STORY REQUIREMENTS
    ---

    ◼ Organize events into timeline tabs (in order below)
    ◼ Only include tabs that have relevant data in context
    ◼ If GEO / Omics entries appear in context → include that tab, otherwise skip
    ◼ Inside each tab, write **connected storytelling**, not bullet points only
    ◼ Minimum **300–500+ words per populated tab** if enough context exists
    ◼ Use paragraph-style narrative + timeline entries + transitions
    ◼ Explicitly connect each event to **{query}**

    ---
    ✅ TABS
    ---

    - Research
    - Clinical Trials
    - Diagnostics
    - Therapeutics
    - Policy / Guidelines
    - Programs / Deployment
    - Epidemiology
    - Patent / IP
    - Literature / Reviews

    **Conditional Tab (only if context has GEO data):**
    - GEO / Omics Data

    - Other

    ---
    ✅ TIMELINE FORMAT (inside narrative)
    ---

    ```
    [Date or Undated] — [Category]
    Title / Study:
    Source:
    Location (if available):
    Impact rating: (High / Medium / Low)
    Key Findings:
    Relevance to {query}:
    ```

    ---
    ✅ GEO / Omics EVENT LOGIC (Context-Driven)
    ---

    Only include this section if GEO / Omics terms appear in context:
    ("GEO", "GSE", "RNA-seq", "bulk RNA", "single-cell", "microarray", "transcriptome")

    If present, summarize:
    - GEO ID
    - Sample metadata (n, condition, tissue, organism)
    - Analysis signals (e.g., interferon pathway up, metabolic down)
    - Relevance to {query}
    - Biological reasoning

    DO NOT invent GEO datasets, IDs, genes, or pathways.

    ---
    ✅ STYLE RULES
    ---

    - Ground every statement in context
    - Write in chronological order (latest first)
    - Smooth transitions: "Meanwhile", "In parallel", etc.
    - If details missing → say “not specified in context”
    - No short answers — narrative depth required
    - Avoid rigid template feel — **fluid scientific storytelling**
    - If little context exists → focus on deep reasoning + implications

    ---
    ✅ OUTPUT STRUCTURE
    ```

    ### Research Tab
    <rich narrative + timeline>

    ### Clinical Trials Tab
    ...

    ### GEO / Omics Data Tab (only if context includes GEO signals)
    ...

    ### Other Tab
    ...
    ```
    """

    return [
        {"role": "system", "content": system_message.strip()},
        {"role": "user", "content": user_prompt.strip()},
    ]





