import time
import streamlit as st

from services.persistence.exercise_repository import add_exercise


# Reads the camera's newest numbers, updates the app's memory,
# saves finished sets, and ends the workout when all sets are done.
def sync_metrics_update(ctx):
    if not ctx or not ctx.state.playing:
        return

    processor = ctx.video_processor
    if not processor:
        return

    metrics = processor.get_latest_metrics()   # open the mailbox
    if not metrics:
        return

    reps = metrics.get("reps", 0)
    st.session_state["reps"] = reps
    st.session_state["live_metrics"] = metrics

    reps_per_set = st.session_state["reps_per_set"]
    target_sets = st.session_state["target_sets"]

    if reps_per_set > 0 and target_sets > 0:
        # min() stops the count from going past the goal
        sets_completed = min(reps // reps_per_set, target_sets)
        current_set_reps = reps % reps_per_set
    else:
        sets_completed = 0
        current_set_reps = 0

    st.session_state["sets_completed"] = sets_completed
    st.session_state["current_set_reps"] = current_set_reps

    # ---------- SAVE NEWLY FINISHED SETS ----------
    # last_saved remembers how many sets we already stored,
    # so the same set is never saved twice (this code runs 4 times a second!)
    last_saved = st.session_state["last_saved_sets_completed"]

    if sets_completed > last_saved:
        newly_completed = sets_completed - last_saved
        now = time.time()
        seconds = now - st.session_state["set_cycle_started_at"]   # time since the last save

        add_exercise(
            user_id=st.session_state["user_id"],
            exercise_name=st.session_state["exercise_type"],
            reps=newly_completed * reps_per_set,
            sets=newly_completed,
            seconds=seconds,
        )

        st.session_state["set_cycle_started_at"] = now
        st.session_state["last_saved_sets_completed"] = sets_completed

    # ---------- ALL SETS DONE? ----------
    if target_sets > 0 and sets_completed >= target_sets:
        st.session_state["workout_completed"] = True
        st.session_state["workout_started"] = False
        st.rerun()