from core.base_exercise import BaseExercise


class ShoulderPressDetector(BaseExercise):
    UP_THRESHOLD = 160     # elbow angle above this = arms pushed up and straight
    DOWN_THRESHOLD = 90    # elbow angle below this = weights back at shoulders
    MIN_VISIBILITY = 0.7

    LEFT_SHOULDER, RIGHT_SHOULDER = 11, 12
    LEFT_ELBOW, RIGHT_ELBOW = 13, 14
    LEFT_WRIST, RIGHT_WRIST = 15, 16
    LEFT_HIP, RIGHT_HIP = 23, 24
    LEFT_KNEE, RIGHT_KNEE = 25, 26

    def reset(self):
        self.reps = 0
        self.stage = None

    def process(self, landmarks):
        if landmarks[self.LEFT_ELBOW].visibility >= landmarks[self.RIGHT_ELBOW].visibility:
            s, e, w, h, k = self.LEFT_SHOULDER, self.LEFT_ELBOW, self.LEFT_WRIST, self.LEFT_HIP, self.LEFT_KNEE
        else:
            s, e, w, h, k = self.RIGHT_SHOULDER, self.RIGHT_ELBOW, self.RIGHT_WRIST, self.RIGHT_HIP, self.RIGHT_KNEE

        elbow_angle = self.calculate_angle(
            self.get_point(landmarks, s), self.get_point(landmarks, e), self.get_point(landmarks, w))

        visible = all(landmarks[i].visibility > self.MIN_VISIBILITY for i in (s, e, w))

        # Press up (angle big), then lower (angle small) = 1 rep, counted on the way down
        if visible:
            if elbow_angle > self.UP_THRESHOLD:
                self.stage = "up"
            if elbow_angle < self.DOWN_THRESHOLD and self.stage == "up":
                self.stage = "down"
                self.reps += 1

        # Where the arm is in the press
        if elbow_angle >= self.UP_THRESHOLD:
            extension_status = "FULL EXTENSION"
        elif elbow_angle >= 130:
            extension_status = "NEARLY EXTENDED"
        elif elbow_angle >= self.DOWN_THRESHOLD:
            extension_status = "PRESSING"
        else:
            extension_status = "START POSITION"

        # Back angle: shoulder - hip - knee (near 180 = standing tall)
        back_angle = self.calculate_angle(
            self.get_point(landmarks, s), self.get_point(landmarks, h), self.get_point(landmarks, k))

        if back_angle >= 160:
            back_arch_status = "Neutral"
        elif back_angle >= 140:
            back_arch_status = "Slight Arch"
        else:
            back_arch_status = "Excessive Arch"

        return {
            "reps": self.reps,
            "elbow_angle": int(elbow_angle),
            "extension_status": extension_status,
            "back_arch_status": back_arch_status,
        }