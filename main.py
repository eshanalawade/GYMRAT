import streamlit as st

from services.persistence.exercise_repository import init_db
from services.auth.login_wall import render_login_wall
from services.state.session_defaults import initial_session_defaults
from services.config.workout_config import EXERCISE_OPTIONS
from pathlib import Path
from services.ui.style_loader import load_css
from streamlit_webrtc import webrtc_streamer, WebRtcMode
from services.vision.exercise_video_processor import VideoProcessorClass


def main():
    st.set_page_config(page_title="Gymrat", page_icon="🏋️", layout="centered")
        # Load our custom look (path is relative to this main.py file)
    load_css(str(Path(__file__).parent / "static" / "style.css"))

    init_db()

    if not render_login_wall():
        return

    # Fill the memory slots (only the empty ones)
    initial_session_defaults()

    workout_started = st.session_state["workout_started"]

    # ---------- SIDEBAR ----------
    with st.sidebar:
        st.title("🏋️ Gymrat")
        st.caption(f"👤 Logged in as {st.session_state['username']}")
        st.divider()

        st.subheader("Workout Plan")

        if not workout_started:
            # Before the workout: show the choices.
            # "key" links each widget to the memory slot of the same name.
            plan_exercise = st.selectbox("Exercise", options=EXERCISE_OPTIONS, key="plan_exercise")
            plan_sets = st.number_input("Sets", min_value=1, max_value=50, step=1, key="plan_sets")
            plan_reps = st.number_input("Reps per set", min_value=1, max_value=50, step=1, key="plan_reps")

            if st.button("Start Workout", width="stretch"):
                # Save the chosen plan and reset the counters
                st.session_state["exercise_type"] = plan_exercise
                st.session_state["target_sets"] = int(plan_sets)
                st.session_state["reps_per_set"] = int(plan_reps)
                st.session_state["reps"] = 0
                st.session_state["current_set_reps"] = 0
                st.session_state["sets_completed"] = 0
                st.session_state["workout_started"] = True
                st.rerun()  # refresh so the sidebar switches to "workout running" mode

        else:
            # During the workout: show the saved plan and an End button
            st.info(
                f"**{st.session_state['exercise_type']}** — "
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

    # ---------- MAIN AREA ----------
    st.title("Gymrat")

    if not workout_started:
        st.info("👈 Choose your exercise, sets and reps in the sidebar, then press Start Workout.")
    else:
        # Shows the camera box with a START button.
        webrtc_streamer(
            key="gymrat-camera",                       # a unique name for this widget
            mode=WebRtcMode.SENDRECV,                  # send video to Python AND show it back
            video_processor_factory=VideoProcessorClass,  # our class above handles each frame
            # STUN server: helps the browser and the app find each other
            rtc_configuration={"iceServers": [{"urls": ["stun:stun.l.google.com:19302"]}]},
            media_stream_constraints={"video": True, "audio": False},  # camera yes, microphone no
            async_processing=True,                     # keep the page responsive
        )


if __name__ == "__main__":
    main()