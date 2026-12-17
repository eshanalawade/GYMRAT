import streamlit as st


# Streamlit re-runs the whole file on every click, so normal variables reset.
# st.session_state is the app's short-term memory: values stay between re-runs.
# This function gives every memory slot a starting value.
def initial_session_defaults():
    defaults = {
        # Is a workout running right now?
        "workout_started": False,

        # What the user chose in the sidebar
        "plan_exercise": "Squats",
        "plan_sets": 3,
        "plan_reps": 10,

        # The plan saved when Start Workout is pressed
        "exercise_type": "",
        "target_sets": 0,
        "reps_per_set": 0,

        # Progress counters (the camera will update these in later steps)
        "reps": 0,
        "current_set_reps": 0,
        "sets_completed": 0,
        "workout_completed": False,   # True after finishing all sets
        "live_metrics": {},           # newest numbers from the camera
        "last_saved_sets_completed": 0,   # how many sets are already saved to the database
        "set_cycle_started_at": 0.0,      # when the current set began (for timing)
    }

    for key, value in defaults.items():
        # Only fill a slot if it is EMPTY, so we never overwrite real progress
        if key not in st.session_state:
            st.session_state[key] = value
            