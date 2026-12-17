import threading
import time
from pathlib import Path

import av
import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
from streamlit_webrtc import VideoProcessorBase

from detectors.squat import SquatDetector
from detectors.pushup import PushUpDetector
from detectors.biceps_curl import BicepsCurlDetector
from detectors.shoulder_press import ShoulderPressDetector
from detectors.lunges import LungesDetector
from services.config.workout_config import POSE_CONNECTIONS, OVERLAY_FIELDS

# Where the model file lives: GYMRAT/ml_models/pose_landmarker_full.task
MODEL_PATH = Path(__file__).parent.parent.parent / "ml_models" / "pose_landmarker_full.task"


class VideoProcessorClass(VideoProcessorBase):
    def __init__(self):
        # Load the pose model once, when the camera starts
        options = vision.PoseLandmarkerOptions(
            base_options=python.BaseOptions(model_asset_path=str(MODEL_PATH)),
            running_mode=vision.RunningMode.VIDEO,
            min_pose_detection_confidence=0.5,
            min_pose_presence_confidence=0.5,
            min_tracking_confidence=0.5,
        )
        self._landmarker = vision.PoseLandmarker.create_from_options(options)

        # One detector per exercise; we pick the right one for each frame
        self._detectors = {
            "Squats": SquatDetector(),
            "Push-ups": PushUpDetector(),
            "Biceps Curls (Dumbbell)": BicepsCurlDetector(),
            "Shoulder Press": ShoulderPressDetector(),
            "Lunges": LungesDetector(),
        }
        self._exercise_type = "Squats"
        self._lock = threading.Lock()   # recv() and the page run in different threads
        self._last_ts = 0
        self._latest_metrics = None     # CHANGE A: the "mailbox" with the newest numbers

    # Called by main.py to tell this class which exercise was chosen
    def set_exercise(self, exercise_type):
        with self._lock:
            if exercise_type != self._exercise_type and exercise_type in self._detectors:
                self._exercise_type = exercise_type
                self._detectors[exercise_type].reset()   # start counting from 0

    def get_exercise(self):
        with self._lock:
            return self._exercise_type

    # CHANGE B: the camera thread puts the newest numbers in the mailbox
    def set_latest_metrics(self, metrics):
        with self._lock:
            self._latest_metrics = dict(metrics)

    # CHANGE B: the page reads them from the mailbox
    def get_latest_metrics(self):
        with self._lock:
            return None if self._latest_metrics is None else dict(self._latest_metrics)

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
                    0.8, (0, 255, 0), 2, cv2.LINE_AA)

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
        exercise = self.get_exercise()

        if result.pose_landmarks:
            landmarks = result.pose_landmarks[0]        # the first person found
            self._draw_skeleton(image, landmarks)

            metrics = self._detectors[exercise].process(landmarks)   # angles + rep counting

            # CHANGE C: save the numbers to the mailbox for the page to read
            metrics["pose_detected"] = True
            self.set_latest_metrics(metrics)

            # Write the reps, then whichever fields this exercise uses
            y = 35
            self._put_text(image, f"{exercise.upper()}  REPS: {metrics['reps']}", y)
            for label, key in OVERLAY_FIELDS[exercise]:
                y += 35
                value = metrics[key]
                suffix = " deg" if key.endswith("_angle") else ""
                self._put_text(image, f"{label}: {value}{suffix}", y)
        else:
            self._put_text(image, "NO POSE DETECTED - show your full body", 35)

            # CHANGE D: keep the old numbers, but note that nobody is in the frame
            with self._lock:
                if self._latest_metrics is not None:
                    self._latest_metrics["pose_detected"] = False

        return av.VideoFrame.from_ndarray(image, format="bgr24")