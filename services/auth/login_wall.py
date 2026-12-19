import streamlit as st

from services.persistence.exercise_repository import get_or_create_user
from services.ui.hero import render_hero


def render_login_wall():
    if st.session_state.get("user_id") is not None:
        return True

    render_hero()
    st.markdown("### Start your session")

    with st.form("login_form"):
        username = st.text_input("Pick a username", placeholder="e.g. esha")
        submit = st.form_submit_button("Let's go", type="primary", width="stretch")

    if submit:
        username = username.strip()

        if not username:
            st.error("Name cannot be empty.")
            return False

        user = get_or_create_user(username)

        st.session_state["user_id"] = user["id"]
        st.session_state["username"] = user["username"]

        st.rerun()

    return False