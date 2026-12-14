# ---------- IMPORTS ----------
import streamlit as st  # Streamlit draws the screen (title, text box, button)

# Bring in the function we wrote in the database file
from services.persistence.exercise_repository import get_or_create_user


# ---------- THE LOGIN SCREEN ----------
# This function does two jobs:
#   - returns True  -> "someone is logged in, continue to the app"
#   - returns False -> "nobody is logged in yet, the login box is showing"
def render_login_wall():

    # st.session_state is the app's short-term memory (it survives clicks and reruns).
    # .get("user_id") returns the saved id, or None if nothing is saved yet.
    # If we already have an id, this person is logged in, so skip the login screen.
    if st.session_state.get("user_id") is not None:
        return True

    # ----- Draw the login screen -----
    st.title("🏋️ Gymrat")                                      # big heading
    st.markdown("### Welcome! Enter a username to start.")      # smaller heading

    # A form groups the text box and button together.
    # Nothing happens until the button is pressed (no rerun on every keystroke).
    with st.form("login_form"):
        # text_input shows a box; whatever you type is stored in the variable "username"
        username = st.text_input("Name (unique)", placeholder="e.g. esha")

        # The button. It becomes True only in the run right after it is clicked.
        submit = st.form_submit_button("Start Session", width="stretch")

    # ----- What happens after the button is clicked -----
    if submit:
        username = username.strip()  # remove extra spaces at the start and end

        # "if not username" is True when the box is empty
        if not username:
            st.error("Name cannot be empty.")  # red error message
            return False                       # stay on the login screen

        # Ask the database: find this name, or create it if new
        user = get_or_create_user(username)

        # Save the user's id and name in the app's memory.
        # Next time this function runs, the check at the top will succeed.
        st.session_state["user_id"] = user["id"]
        st.session_state["username"] = user["username"]

        # Refresh the page immediately so the app moves past the login screen
        st.rerun()

    # If we reach here, nobody has logged in yet
    return False