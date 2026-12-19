import time
from pathlib import Path

import pandas as pd
import streamlit as st
from streamlit_webrtc import webrtc_streamer, WebRtcMode

from services.persistence.exercise_repository import init_db, get_history
from services.auth.login_wall import render_login_wall
from services.state.session_defaults import initial_session_defaults
from services.config.workout_config import EXERCISE_OPTIONS, OVERLAY_FIELDS
from services.ui.style_loader import load_css
from services.ui.hero import (
    render_hero, render_feature_cards, render_steps, render_pills, render_coach_card,
)
from services.vision.exercise_video_processor import VideoProcessorClass
from services.vision.turn import get_rtc_configuration
from services.tracking.metrics import sync_metrics_update
from services.coaching.coach import get_coach_message
from services.coaching.speech import queue_speech, speak_pending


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

        st.toggle("🔊 Coach voice", key="voice_on")
        if st.button("Test voice", width="stretch"):
            queue_speech(get_coach_message("voice_test"))

        st.divider()
        st.subheader("Workout Plan")

        if not workout_started:
            plan_exercise = st.selectbox("Exercise", options=EXERCISE_OPTIONS, key="plan_exercise")
            plan_sets = st.number_input("Sets", min_value=1, max_value=50, step=1, key="plan_sets")
            plan_reps = st.number_input("Reps per set", min_value=1, max_value=50, step=1, key="plan_reps")

            if st.button("Start Workout", type="primary", width="stretch"):
                st.session_state["exercise_type"] = plan_exercise
                st.session_state["target_sets"] = int(plan_sets)
                st.session_state["reps_per_set"] = int(plan_reps)
                st.session_state["reps"] = 0
                st.session_state["current_set_reps"] = 0
                st.session_state["sets_completed"] = 0
                st.session_state["workout_completed"] = False
                st.session_state["live_metrics"] = {}
                st.session_state["last_saved_sets_completed"] = 0
                st.session_state["set_cycle_started_at"] = time.time()
                st.session_state["workout_started"] = True
                queue_speech(get_coach_message("workout_started"))
                st.rerun()
        else:
            exercise = st.session_state["exercise_type"]

            st.info(
                f"**{exercise}**: "
                f"{st.session_state['target_sets']} sets / "
                f"{st.session_state['reps_per_set']} reps"
            )

            if st.button("End Workout", width="stretch"):
                st.session_state["workout_started"] = False
                queue_speech(get_coach_message("workout_ended"))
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

            st.divider()
            st.subheader(f"{exercise} Metrics")
            live = st.session_state["live_metrics"]
            for label, key in OVERLAY_FIELDS[exercise]:
                value = live.get(key, "N/A")
                suffix = "°" if key.endswith("_angle") and value != "N/A" else ""
                st.metric(label.title(), f"{value}{suffix}")

    # ---------- MAIN AREA ----------
    ctx = None

    if not workout_started:
        if st.session_state["workout_completed"]:
            st.success("🎉 Workout complete! Great job.")

        render_hero()
        render_feature_cards()
        render_steps()
    else:
        target_sets = st.session_state["target_sets"]
        current_set = min(st.session_state["sets_completed"] + 1, target_sets)
        render_pills(st.session_state["exercise_type"], current_set, target_sets)

        if st.session_state["last_phrase"]:
            render_coach_card(st.session_state["last_phrase"])

        ctx = webrtc_streamer(
            key="gymrat-camera",
            mode=WebRtcMode.SENDRECV,
            video_processor_factory=VideoProcessorClass,
            rtc_configuration=get_rtc_configuration(),
            media_stream_constraints={"video": True, "audio": False},
            async_processing=True,
        )

        if ctx.video_processor:
            ctx.video_processor.set_exercise(st.session_state["exercise_type"])

        sync_metrics_update(ctx)

        # Overall progress bar for the whole workout
        total_target = target_sets * st.session_state["reps_per_set"]
        if total_target > 0:
            done = st.session_state["reps"]
            st.progress(min(done / total_target, 1.0), text=f"{done} / {total_target} reps")

    # ---------- WORKOUT HISTORY ----------
    st.divider()
    st.subheader("Workout history")

    rows = get_history(st.session_state["user_id"])

    if rows:
        df = pd.DataFrame([dict(r) for r in rows])
        df.columns = ["Exercise", "Date", "Reps", "Sets", "Time (sec)"]

        # Stat cards and chart only when no workout is running
        # (the page refreshes 4 times a second during a workout)
        if not workout_started:
            c1, c2, c3 = st.columns(3)
            c1.metric("Total reps", int(df["Reps"].sum()))
            c2.metric("Total sets", int(df["Sets"].sum()))
            c3.metric("Active days", int(df["Date"].nunique()))
            st.bar_chart(df.groupby("Date")["Reps"].sum(), color="#C8FF2E")

        df["Time (sec)"] = df["Time (sec)"].round(0).astype(int)
        st.dataframe(df, hide_index=True, width="stretch")
    else:
        st.info("No workout history yet. Finish a set and it will appear here.")

    # ---------- VOICE ----------
    speak_pending()

    # ---------- LIVE REFRESH ----------
    if ctx is not None and ctx.state.playing:
        time.sleep(0.25)
        st.rerun()


if __name__ == "__main__":
    main()