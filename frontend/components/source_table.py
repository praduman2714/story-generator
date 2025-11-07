import streamlit as st
import pandas as pd

def render_sources(sources):
    """Display top supporting documents with links."""
    if not sources:
        st.info("No supporting sources available.")
        return
    df = pd.DataFrame(sources)
    st.markdown("### 📚 Supporting Sources")
    st.dataframe(df[["source", "url", "score", "text_preview"]])
