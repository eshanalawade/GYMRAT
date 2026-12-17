import time
from pathlib import Path

import streamlit as st
from streamlit_webrtc import webrtc_streamer, WebRtcMode

from services.persistence.exercise_repository import init_db
from services.auth.login_wall import render_login_wall
from services.state.session_defaults import initial_session_defaults
from services.config.workout_config import EXERCISE_OPTIONS, OVERLAY_FIELDS
from services.ui.style_loader import load_css
from services.vision.exercise_video_processor import VideoProcessorClass
from services.tracking.metrics import sync_metrics_update


def main():
    st.set_page_config(page_title="Gymrat", page_icon="🏋️", layout="centered")
    load_css(str(Path(__file__).parent / "static" / "style.css"))

    init_db()

    if not render_login_wall():
        return

    initial_session_defaults()

    workout_started = st.session_state["workout_started"]

    # ---------- SIDEBAR ----------
    with st.sidebar:
        st.title("🏋️ Gymrat")
        st.caption(f"👤 Logged in as {st.session_state['username']}")
        st.divider()

        st.subheader("Workout Plan")

        if not workout_started:
            plan_exercise = st.selectbox("Exercise", options=EXERCISE_OPTIONS, key="plan_exercise")
            plan_sets = st.number_input("Sets", min_value=1, max_value=50, step=1, key="plan_sets")
            plan_reps = st.number_input("Reps per set", min_value=1, max_value=50, step=1, key="plan_reps")

            if st.button("Start Workout", width="stretch"):
                st.session_state["exercise_type"] = plan_exercise
                st.session_state["target_sets"] = int(plan_sets)
                st.session_state["reps_per_set"] = int(plan_reps)
                st.session_state["reps"] = 0
                st.session_state["current_set_reps"] = 0
                st.session_state["sets_completed"] = 0
                st.session_state["workout_completed"] = False
                st.session_state["live_metrics"] = {}
                st.session_state["workout_started"] = True
                st.rerun()
        else:
            exercise = st.session_state["exercise_type"]

            st.info(
                f"**{exercise}** — "
                f"{st.session_state['target_sets']} sets / "
                f"{st.session_state['reps_per_set']} reps"
            )

            if st.button("End Workout", width="stretch"):
                st.session_state["workout_started"] = False
                st.rerun()

            st.divider()
            st.subheader("Progress")
            st.metric("Total Reps", st.session_state["reps"])
            st.metric(
                "Current Set Reps",
                f"{st.session_state['current_set_reps']} / {st.session_state['reps_per_set']}",
            )
            st.metric(
                "Sets Completed",
                f"{st.session_state['sets_completed']} / {st.session_state['target_sets']}",
            )

            # The live angles/statuses for THIS exercise (same list used on the video)
            st.divider()
            st.subheader(f"{exercise} Metrics")
            live = st.session_state["live_metrics"]
            for label, key in OVERLAY_FIELDS[exercise]:
                value = live.get(key, "N/A")
                suffix = "°" if key.endswith("_angle") and value != "N/A" else ""
                st.metric(label.title(), f"{value}{suffix}")

    # ---------- MAIN AREA ----------
    st.title("Gymrat")

    # Shown once after the last set is finished
    if st.session_state["workout_completed"] and not workout_started:
        st.success("🎉 Workout complete! Great job.")

    if not workout_started:
        st.info("👈 Choose your exercise, sets and reps in the sidebar, then press Start Workout.")
    else:
        ctx = webrtc_streamer(
            key="gymrat-camera",
            mode=WebRtcMode.SENDRECV,
            video_processor_factory=VideoProcessorClass,
            rtc_configuration={"iceServers": [{"urls": ["stun:stun.l.google.com:19302"]}]},
            media_stream_constraints={"video": True, "audio": False},
            async_processing=True,
        )

        # Tell the camera code which exercise was chosen
        if ctx.video_processor:
            ctx.video_processor.set_exercise(st.session_state["exercise_type"])

        # Pull the newest numbers from the camera into the app's memory
        sync_metrics_update(ctx)

        # While the camera is running, refresh the page 4 times a second
        # so the sidebar numbers keep moving
        if ctx.state.playing:
            time.sleep(0.25)
            st.rerun()


if __name__ == "__main__":
    main()