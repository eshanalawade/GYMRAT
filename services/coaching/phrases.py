# Everything the coach can say. Each key has several versions,
# and one is picked at random so the coach doesn't sound like a robot.
PHRASES = {
    # ----- Big moments (always spoken) -----
    "workout_started": [
        "Let's go! Show me your best form.",
        "Time to work! Eyes forward, let's start.",
        "Ready when you are. Let's get moving!",
    ],
    "set_completed": [
        "Set complete! Take a quick rest, you earned it.",
        "Nice set! Breathe and shake it out.",
        "Great work! Rest for a moment.",
    ],
    "workout_completed": [
        "Workout complete! Fantastic effort today.",
        "That's all your sets! Great job, champion.",
        "Done! You crushed it.",
    ],
    "workout_ended": [
        "Workout ended. Good effort today!",
        "Session stopped. Nice work!",
    ],
    "voice_test": [
        "Voice check. Let's get to work!",
    ],

    # ----- Camera cannot see you -----
    "no_pose": [
        "I can't see you. Step back so your full body is in the frame.",
        "Please step into the camera frame.",
    ],

    # ----- Form corrections -----
    "squat_leaning": [
        "Chest up! You're leaning too far forward.",
        "Keep your back straighter as you squat.",
    ],
    "pushup_body": [
        "Keep your body in one straight line.",
        "Tighten your core and straighten your body.",
    ],
    "pushup_sag": [
        "Your hips are sagging. Lift them up.",
        "Squeeze your core and lift your hips.",
    ],
    "pushup_piked": [
        "Hips too high. Lower them into a straight line.",
        "Bring your hips down level with your shoulders.",
    ],
    "curl_swing": [
        "Stop swinging! Keep your body still.",
        "Slow and controlled. No swinging.",
    ],
    "curl_elbow": [
        "Keep your elbow tucked by your side.",
        "Pin your elbow in. Don't let it drift.",
    ],
    "press_arch": [
        "You're arching your back. Brace your core.",
        "Ribs down and core tight as you press.",
    ],
    "lunge_balance": [
        "Stay balanced. Keep your shoulders over your hips.",
        "Steady! Don't lean to the side.",
    ],
}