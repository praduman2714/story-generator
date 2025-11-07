import streamlit as st
import time

def show_loader(message="Fetching and generating story..."):
    with st.spinner(message):
        time.sleep(1)  # Just for smooth UX transition
