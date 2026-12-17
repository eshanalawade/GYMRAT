from core.base_exercise import BaseExercise


class LungesDetector(BaseExercise):
    DOWN_THRESHOLD = 100       # front knee angle below this = deep in the lunge
    UP_THRESHOLD = 160         # front knee angle above this = standing again
    MIN_VISIBILITY = 0.7
    BALANCE_TOLERANCE = 0.10   # how far shoulders may sit sideways from the hips

    LEFT_SHOULDER, RIGHT_SHOULDER = 11, 12
    LEFT_HIP, RIGHT_HIP = 23, 24
    LEFT_KNEE, RIGHT_KNEE = 25, 26
    LEFT_ANKLE, RIGHT_ANKLE = 27, 28

    def reset(self):
        self.reps = 0
        self.stage = None

    def process(self, landmarks):
        left_knee = self.calculate_angle(
            self.get_point(landmarks, self.LEFT_HIP),
            self.get_point(landmarks, self.LEFT_KNEE),
            self.get_point(landmarks, self.LEFT_ANKLE))
        right_knee = self.calculate_angle(
            self.get_point(landmarks, self.RIGHT_HIP),
            self.get_point(landmarks, self.RIGHT_KNEE),
            self.get_point(landmarks, self.RIGHT_ANKLE))

        # The front leg is the one with the more bent knee (smaller angle)
        if left_knee <= right_knee:
            front_knee_angle = left_knee
            hip, knee, ankle, shoulder = self.LEFT_HIP, self.LEFT_KNEE, self.LEFT_ANKLE, self.LEFT_SHOULDER
        else:
            front_knee_angle = right_knee
            hip, knee, ankle, shoulder = self.RIGHT_HIP, self.RIGHT_KNEE, self.RIGHT_ANKLE, self.RIGHT_SHOULDER

        visible = all(landmarks[i].visibility > self.MIN_VISIBILITY for i in (hip, knee, ankle))

        if visible:
            if front_knee_angle < self.DOWN_THRESHOLD:
                self.stage = "down"
            if front_knee_angle > self.UP_THRESHOLD and self.stage == "down":
                self.stage = "up"
                self.reps += 1

        # Torso angle: shoulder - hip - knee (bigger = more upright)
        torso_angle = self.calculate_angle(
            self.get_point(landmarks, shoulder), self.get_point(landmarks, hip), self.get_point(landmarks, knee))

        # Balance: shoulders should stay roughly above the hips
        shoulder_mid_x = (landmarks[self.LEFT_SHOULDER].x + landmarks[self.RIGHT_SHOULDER].x) / 2
        hip_mid_x = (landmarks[self.LEFT_HIP].x + landmarks[self.RIGHT_HIP].x) / 2
        balance_status = "BALANCED" if abs(shoulder_mid_x - hip_mid_x) <= self.BALANCE_TOLERANCE else "OFF BALANCE"

        return {
            "reps": self.reps,
            "front_knee_angle": int(front_knee_angle),
            "torso_angle": int(torso_angle),
            "balance_status": balance_status,
        }