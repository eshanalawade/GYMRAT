import time
from pathlib import Path

import av
import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
from streamlit_webrtc import VideoProcessorBase

from detectors.squat import SquatDetector
from services.config.workout_config import POSE_CONNECTIONS

# Where the model file lives: GYMRAT/ml_models/pose_landmarker_full.task
MODEL_PATH = Path(__file__).parent.parent.parent / "ml_models" / "pose_landmarker_full.task"


class VideoProcessorClass(VideoProcessorBase):
    def __init__(self):
        # Load the pose model once, when the camera starts
        options = vision.PoseLandmarkerOptions(
            base_options=python.BaseOptions(model_asset_path=str(MODEL_PATH)),
            running_mode=vision.RunningMode.VIDEO,   # we feed it a video stream
            min_pose_detection_confidence=0.5,
            min_pose_presence_confidence=0.5,
            min_tracking_confidence=0.5,
        )
        self._landmarker = vision.PoseLandmarker.create_from_options(options)

        # Step 6: only the squat detector exists so far
        self._detector = SquatDetector()
        self._last_ts = 0

    # Draw lines between joints, and a dot on each visible point
    def _draw_skeleton(self, image, landmarks):
        h, w = image.shape[:2]

        for start, end in POSE_CONNECTIONS:
            p1, p2 = landmarks[start], landmarks[end]
            if p1.visibility > 0.5 and p2.visibility > 0.5:
                cv2.line(image, (int(p1.x * w), int(p1.y * h)),
                         (int(p2.x * w), int(p2.y * h)), (0, 255, 0), 4)

        for lm in landmarks:
            if lm.visibility > 0.5:
                cv2.circle(image, (int(lm.x * w), int(lm.y * h)), 5, (255, 0, 0), -1)

    # Write text on the video
    def _put_text(self, image, text, y):
        cv2.putText(image, text, (20, y), cv2.FONT_HERSHEY_SIMPLEX,
                    0.9, (0, 255, 0), 2, cv2.LINE_AA)

    # Called for EVERY camera frame (about 30 times a second)
    def recv(self, frame):
        image = cv2.flip(frame.to_ndarray(format="bgr24"), 1)   # mirror

        # MediaPipe wants RGB colours; the frame is BGR, so convert
        rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)

        # The model needs a timestamp that always increases
        ts = int(time.monotonic() * 1000)
        if ts <= self._last_ts:
            ts = self._last_ts + 1
        self._last_ts = ts

        result = self._landmarker.detect_for_video(mp_image, ts)

        if result.pose_landmarks:
            landmarks = result.pose_landmarks[0]        # the first person found
            self._draw_skeleton(image, landmarks)

            metrics = self._detector.process(landmarks)  # angles + rep counting
            self._put_text(image, f"REPS: {metrics['reps']}", 40)
            self._put_text(image, f"KNEE: {metrics['knee_angle']} deg", 80)
            self._put_text(image, f"DEPTH: {metrics['depth_status']}", 120)
        else:
            self._put_text(image, "NO POSE DETECTED - step back so your full body is visible", 40)

        return av.VideoFrame.from_ndarray(image, format="bgr24")