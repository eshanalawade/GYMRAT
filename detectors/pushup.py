from core.base_exercise import BaseExercise


class PushUpDetector(BaseExercise):
    DOWN_THRESHOLD = 90       # elbow angle below this = chest is low
    UP_THRESHOLD = 160        # elbow angle above this = arms straight again
    MIN_VISIBILITY = 0.7
    HIP_SAG_TOLERANCE = 0.08  # how far the hips may drift from a straight line

    LEFT_SHOULDER, RIGHT_SHOULDER = 11, 12
    LEFT_ELBOW, RIGHT_ELBOW = 13, 14
    LEFT_WRIST, RIGHT_WRIST = 15, 16
    LEFT_HIP, RIGHT_HIP = 23, 24
    LEFT_ANKLE, RIGHT_ANKLE = 27, 28

    def reset(self):
        self.reps = 0
        self.stage = None

    def process(self, landmarks):
        # Use the side of the body the camera sees best
        if landmarks[self.LEFT_ELBOW].visibility >= landmarks[self.RIGHT_ELBOW].visibility:
            s, e, w, h, a = self.LEFT_SHOULDER, self.LEFT_ELBOW, self.LEFT_WRIST, self.LEFT_HIP, self.LEFT_ANKLE
        else:
            s, e, w, h, a = self.RIGHT_SHOULDER, self.RIGHT_ELBOW, self.RIGHT_WRIST, self.RIGHT_HIP, self.RIGHT_ANKLE

        # Elbow angle: shoulder - elbow - wrist
        elbow_angle = self.calculate_angle(
            self.get_point(landmarks, s), self.get_point(landmarks, e), self.get_point(landmarks, w))

        # Body line angle: shoulder - hip - ankle (180 = perfectly straight)
        body_angle = self.calculate_angle(
            self.get_point(landmarks, s), self.get_point(landmarks, h), self.get_point(landmarks, a))

        # Where the hip SHOULD be: halfway (up/down) between shoulder and ankle
        expected_hip_y = (landmarks[s].y + landmarks[a].y) / 2
        hip_deviation = landmarks[h].y - expected_hip_y   # positive = hip too low

        visible = all(landmarks[i].visibility > self.MIN_VISIBILITY for i in (s, e, w, h))

        # Same two-step counting as squats: go low, then come back up
        if visible:
            if elbow_angle < self.DOWN_THRESHOLD:
                self.stage = "down"
            if elbow_angle > self.UP_THRESHOLD and self.stage == "down":
                self.stage = "up"
                self.reps += 1

        if body_angle > 160:
            body_alignment = "Straight"
        elif body_angle > 140:
            body_alignment = "Slight Bend"
        else:
            body_alignment = "Poor Form"

        if abs(hip_deviation) <= self.HIP_SAG_TOLERANCE:
            hip_status = "LEVEL"
        elif hip_deviation > self.HIP_SAG_TOLERANCE:
            hip_status = "SAGGING"
        else:
            hip_status = "PIKED UP"

        return {
            "reps": self.reps,
            "elbow_angle": int(elbow_angle),
            "body_alignment": body_alignment,
            "hip_status": hip_status,
        }