import streamlit as st


# Streamlit re-runs the whole file on every click, so normal variables reset.
# st.session_state is the app's short-term memory: values stay between re-runs.
# This function gives every memory slot a starting value.
def initial_session_defaults():
    defaults = {
        # Is a workout running right now?
        "workout_started": False,
        "workout_completed": False,   # True after finishing all sets

        # What the user chose in the sidebar
        "plan_exercise": "Squats",
        "plan_sets": 3,
        "plan_reps": 10,

        # The plan saved when Start Workout is pressed
        "exercise_type": "",
        "target_sets": 0,
        "reps_per_set": 0,

        # Progress counters (the camera updates these)
        "reps": 0,
        "current_set_reps": 0,
        "sets_completed": 0,
        "live_metrics": {},           # newest numbers from the camera

        # Saving to the database
        "last_saved_sets_completed": 0,   # how many sets are already saved
        "set_cycle_started_at": 0.0,      # when the current set began (for timing)

        # Voice coach
        "voice_on": True,             # the sidebar voice switch
        "last_spoken_at": 0.0,        # when the coach last spoke (for the cooldown)
        "last_phrase": "",            # the last sentence spoken (to avoid repeats)
    }

    for key, value in defaults.items():
        # Only fill a slot if it is EMPTY, so we never overwrite real progress
        if key not in st.session_state:
            st.session_state[key] = value