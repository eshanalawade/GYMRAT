import streamlit as st


# Reads the camera's newest numbers and updates the app's memory.
# Called on every page refresh while the camera is running.
def sync_metrics_update(ctx):
    # Do nothing until the camera is actually playing
    if not ctx or not ctx.state.playing:
        return

    processor = ctx.video_processor
    if not processor:
        return

    metrics = processor.get_latest_metrics()   # open the mailbox
    if not metrics:
        return

    # Save the live numbers so the sidebar can show them
    reps = metrics.get("reps", 0)
    st.session_state["reps"] = reps
    st.session_state["live_metrics"] = metrics

    reps_per_set = st.session_state["reps_per_set"]
    target_sets = st.session_state["target_sets"]

    # Example: 25 reps with 10 reps per set -> 2 sets done, 5 reps into the next
    if reps_per_set > 0 and target_sets > 0:
        sets_completed = reps // reps_per_set     # // = whole-number division
        current_set_reps = reps % reps_per_set    # % = the remainder
    else:
        sets_completed = 0
        current_set_reps = 0

    st.session_state["sets_completed"] = sets_completed
    st.session_state["current_set_reps"] = current_set_reps

    # All sets done? End the workout and refresh the page
    if target_sets > 0 and sets_completed >= target_sets:
        st.session_state["workout_completed"] = True
        st.session_state["workout_started"] = False
        st.rerun()