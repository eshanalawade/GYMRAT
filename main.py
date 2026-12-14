# ---------- IMPORTS ----------
import streamlit as st  # Streamlit draws the page

# The database function that creates the tables
from services.persistence.exercise_repository import init_db

# The login screen function we just wrote
from services.auth.login_wall import render_login_wall


# ---------- THE MAIN FUNCTION ----------
# We put the app inside a function called main() so the code is organised
# and starts from one clear place.
def main():

    # Page settings: browser tab title, tab icon, and layout.
    # This MUST be the first Streamlit command in the file.
    st.set_page_config(page_title="Gymrat", page_icon="🏋️", layout="centered")

    # Make sure data.db and its tables exist.
    # Safe to run every time because of "IF NOT EXISTS".
    init_db()

    # Show the login screen.
    # It returns False while nobody is logged in.
    # "not False" is True, so we stop here with return and nothing below runs.
    if not render_login_wall():
        return

    # ----- Everything below only runs AFTER login -----
    st.title("🏋️ Gymrat")
    st.write(f"Welcome, {st.session_state['username']}!")  # f"..." inserts the saved name


# ---------- START POINT ----------
# This means: "only run main() when this file is started directly".
# Streamlit does that when you run: python -m streamlit run main.py
if __name__ == "__main__":
    main()