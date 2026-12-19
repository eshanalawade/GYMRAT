# 🏋️ Gymrat: Real-time AI Gym Coach

Counts your reps and flags form mistakes from a webcam. Runs in the browser.

**[Live demo](https://gymrat-4qgctppgxxg4afgvytkvwk.streamlit.app/)** · Demo video: coming soon

## What it does
- Tracks 33 body landmarks in real time using MediaPipe Pose
- Counts reps for 5 exercises: squats, push-ups, biceps curls, shoulder press, lunges
- Flags form issues (sagging hips, swinging torso, leaning, etc.) with on-screen coaching
- Tracks sets, reps and time, and saves workout history per user (SQLite)

## How it works
1. The browser streams webcam video to the Python server over **WebRTC**
2. **MediaPipe** (a pretrained CNN-based model) returns 33 body landmarks per frame
3. Angle calculations and a simple state machine count reps and check form
4. **Streamlit** shows live stats, and finished sets are saved to **SQLite**

## Tech stack
Python · Streamlit · streamlit-webrtc · MediaPipe · OpenCV · NumPy · pandas · SQLite

## Run locally
```
py -3.12 -m pip install -r requirements.txt
py -3.12 -m streamlit run main.py
```
(On Mac or Linux, use `python3` instead of `py -3.12`.)

## Project structure
- `main.py`: the app screen
- `detectors/`: one file per exercise (rep counting and form rules)
- `core/`: shared angle maths
- `services/`: login, database, camera processing, coach, settings
- `ml_models/`: the MediaPipe pose model file

## Limitations
- Works best with the full body visible, good lighting and a side or front view
- Form rules use hand-tuned thresholds (2D angles), not a trained classifier
- Voice feedback is experimental

## Next steps
- Train a form classifier on keypoints and evaluate its accuracy
- Compare MediaPipe with MoveNet and YOLO-pose
- Progress charts