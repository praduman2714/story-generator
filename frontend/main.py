import streamlit as st
from api_client import fetch_biomedical_story
from components.story_viewer import render_story
from components.source_table import render_sources
from components.loader import show_loader

st.set_page_config(page_title="🧬 Biomedical Story Engine", layout="wide")

st.title("🧬 Biomedical Storytelling Engine")
st.markdown("Enter a biomedical topic to automatically fetch, analyze, and narrate scientific insights.")

# Sidebar configuration
st.sidebar.header("⚙️ Settings")
limit = st.sidebar.slider("Number of documents to fetch", 10, 20, 200, 50)

# User Input
topic = st.text_input("🔍 Enter a biomedical topic:", placeholder="e.g. malaria")

if st.button("Generate Story"):
    if not topic.strip():
        st.warning("Please enter a topic to continue.")
    else:
        show_loader()

        with st.spinner(f"Fetching data and generating story for '{topic}'..."):
            result = fetch_biomedical_story(topic, limit)

        if "error" in result:
            st.error(f"API Error: {result['error']}")
        else:
            st.success(result.get("message", "Story generated successfully!"))
            render_story(result.get("story", ""))
            render_sources(result.get("sources", []))
