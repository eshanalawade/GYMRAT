import random
import time

import streamlit as st

from services.coaching.phrases import PHRASES

COOLDOWN_SECONDS = 6          # minimum gap between form corrections
SQUAT_LEAN_ANGLE = 45         # hip angle below this = folded far forward (tune if needed)

# These always get spoken, ignoring the cooldown
MAJOR_EVENTS = {
    "workout_started", "set_completed", "workout_completed",
    "workout_ended", "voice_test",
}


# Looks at the camera numbers and returns the NAME of a problem (a key in PHRASES),
# or None when the form looks fine.
def find_form_issue(exercise, metrics):
    if exercise == "Squats":
        if metrics.get("back_angle", 180) < SQUAT_LEAN_ANGLE:
            return "squat_leaning"

    elif exercise == "Push-ups":
        if metrics.get("hip_status") == "SAGGING":
            return "pushup_sag"
        if metrics.get("hip_status") == "PIKED UP":
            return "pushup_piked"
        if metrics.get("body_alignment") == "Poor Form":
            return "pushup_body"

    elif exercise == "Biceps Curls (Dumbbell)":
        if metrics.get("swing_status") == "SWINGING":
            return "curl_swing"
        if metrics.get("shoulder_status") == "ELBOW DRIFTING":
            return "curl_elbow"

    elif exercise == "Shoulder Press":
        if metrics.get("back_arch_status") == "Excessive Arch":
            return "press_arch"

    elif exercise == "Lunges":
        if metrics.get("balance_status") == "OFF BALANCE":
            return "lunge_balance"

    return None


# The one function the rest of the app calls.
# Returns a sentence to speak, or None if the coach should stay quiet.
def get_coach_message(event, exercise=None, metrics=None):
    now = time.time()

    if event in MAJOR_EVENTS:
        key = event
    else:
        if event == "no_pose_detected":
            key = "no_pose"
        else:
            key = find_form_issue(exercise, metrics or {})

        if key is None:
            return None   # nothing to say

        # Too soon since the last thing we said? Stay quiet (no nagging).
        if now - st.session_state["last_spoken_at"] < COOLDOWN_SECONDS:
            return None

    # Pick a random version, but avoid repeating the sentence just spoken
    options = [p for p in PHRASES[key] if p != st.session_state["last_phrase"]]
    text = random.choice(options or PHRASES[key])

    st.session_state["last_spoken_at"] = now
    st.session_state["last_phrase"] = text
    return text