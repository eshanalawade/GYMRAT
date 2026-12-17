# The exercises shown in the dropdown.
# Keeping them in one list means we change them in ONE place only.
EXERCISE_OPTIONS = [
    "Squats",
    "Push-ups",
    "Biceps Curls (Dumbbell)",
    "Shoulder Press",
    "Lunges",
]

# Pairs of MediaPipe point numbers to join with lines (the skeleton)
POSE_CONNECTIONS = [
    (11, 12), (11, 13), (13, 15), (12, 14), (14, 16),        # shoulders and arms
    (11, 23), (12, 24), (23, 24),                            # torso and hips
    (23, 25), (24, 26), (25, 27), (26, 28),                  # legs
    (27, 29), (28, 30), (29, 31), (30, 32), (27, 31), (28, 32),  # feet
]

# For each exercise: (label shown on video, name of the value in the detector's results)
OVERLAY_FIELDS = {
    "Squats": [("KNEE", "knee_angle"), ("DEPTH", "depth_status")],
    "Push-ups": [("ELBOW", "elbow_angle"), ("BODY", "body_alignment"), ("HIP", "hip_status")],
    "Biceps Curls (Dumbbell)": [("ELBOW", "elbow_angle"), ("SHOULDER", "shoulder_status"), ("SWING", "swing_status")],
    "Shoulder Press": [("ELBOW", "elbow_angle"), ("ARMS", "extension_status"), ("BACK", "back_arch_status")],
    "Lunges": [("FRONT KNEE", "front_knee_angle"), ("TORSO", "torso_angle"), ("BALANCE", "balance_status")],
}