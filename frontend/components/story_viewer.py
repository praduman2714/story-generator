import streamlit as st

def render_story(story_text: str):
    """Display the biomedical story with clean formatting in Streamlit."""
    if not story_text:
        st.warning("No story generated.")
        return

    st.markdown("## 🧠 Biomedical Story\n")

    # Split the story by double newlines or explicit sections
    # Replace '\n\n' with actual paragraph breaks
    paragraphs = story_text.split("\n\n")

    for para in paragraphs:
        # Optional: make headings bold if paragraph starts with a known section title
        if para.lower().startswith(("historical", "key discoveries", "modern advances", "geographically", "future directions", "summary", "references")):
            st.markdown(f"**{para}**\n")
        else:
            st.markdown(para + "\n")  # normal paragraph

        st.markdown("---")  # horizontal line to separate sections
