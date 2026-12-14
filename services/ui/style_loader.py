import os
import streamlit as st


# Reads a CSS file and hands it to the page.
def load_css(file_path):
    # Only try if the file really exists (avoids a crash from a typo)
    if os.path.exists(file_path):
        with open(file_path, encoding="utf-8") as f:
            # <style> tags tell the browser "this text is CSS".
            # unsafe_allow_html=True lets Streamlit accept raw HTML.
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)