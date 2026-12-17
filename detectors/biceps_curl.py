import math
from core.base_exercise import BaseExercise


class BicepsCurlDetector(BaseExercise):
    UP_THRESHOLD = 50          # elbow angle below this = dumbbell lifted
    DOWN_THRESHOLD = 160       # elbow angle above this = arm lowered
    MIN_VISIBILITY = 0.7
    ELBOW_DRIFT_TOLERANCE = 0.06   # how far the elbow may move away from the shoulder
    SWING_THRESHOLD = 15           # torso lean (degrees) before we call it swinging

    LEFT_SHOULDER, RIGHT_SHOULDER = 11, 12
    LEFT_ELBOW, RIGHT_ELBOW = 13, 14
    LEFT_WRIST, RIGHT_WRIST = 15, 16
    LEFT_HIP, RIGHT_HIP = 23, 24

    def reset(self):
        self.reps = 0
        self.stage = None

    def process(self, landmarks):
        # Use the arm the camera sees best
        if landmarks[self.LEFT_ELBOW].visibility >= landmarks[self.RIGHT_ELBOW].visibility:
            s, e, w = self.LEFT_SHOULDER, self.LEFT_ELBOW, self.LEFT_WRIST
        else:
            s, e, w = self.RIGHT_SHOULDER, self.RIGHT_ELBOW, self.RIGHT_WRIST

        elbow_angle = self.calculate_angle(
            self.get_point(landmarks, s), self.get_point(landmarks, e), self.get_point(landmarks, w))

        visible = all(landmarks[i].visibility > self.MIN_VISIBILITY for i in (s, e, w))

        # Lift (angle small) then lower (angle large) = 1 rep, counted on the way down
        if visible:
            if elbow_angle < self.UP_THRESHOLD:
                self.stage = "up"
            if elbow_angle > self.DOWN_THRESHOLD and self.stage == "up":
                self.stage = "down"
                self.reps += 1

        # Elbow should stay beside the body: compare elbow x to shoulder x
        elbow_drift = abs(landmarks[e].x - landmarks[s].x)
        shoulder_status = "STABLE" if elbow_drift <= self.ELBOW_DRIFT_TOLERANCE else "ELBOW DRIFTING"

        # Torso lean: angle of the shoulders-to-hips line from vertical
        sh_x = (landmarks[self.LEFT_SHOULDER].x + landmarks[self.RIGHT_SHOULDER].x) / 2
        sh_y = (landmarks[self.LEFT_SHOULDER].y + landmarks[self.RIGHT_SHOULDER].y) / 2
        hip_x = (landmarks[self.LEFT_HIP].x + landmarks[self.RIGHT_HIP].x) / 2
        hip_y = (landmarks[self.LEFT_HIP].y + landmarks[self.RIGHT_HIP].y) / 2
        dx, dy = abs(sh_x - hip_x), abs(sh_y - hip_y)
        lean = math.degrees(math.atan2(dx, dy)) if dy != 0 else 0.0

        swing_status = "NO SWING" if lean <= self.SWING_THRESHOLD else "SWINGING"

        return {
            "reps": self.reps,
            "elbow_angle": int(elbow_angle),
            "shoulder_status": shoulder_status,
            "swing_status": swing_status,
        }