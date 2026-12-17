from core.base_exercise import BaseExercise


class SquatDetector(BaseExercise):
    DOWN_THRESHOLD = 100   # knee angle below this = "down"
    UP_THRESHOLD = 160     # knee angle above this = "standing up again"
    MIN_VISIBILITY = 0.7   # ignore points MediaPipe is unsure about

    # Point numbers from MediaPipe's 33-point body map
    LEFT_SHOULDER, RIGHT_SHOULDER = 11, 12
    LEFT_HIP, RIGHT_HIP = 23, 24
    LEFT_KNEE, RIGHT_KNEE = 25, 26
    LEFT_ANKLE, RIGHT_ANKLE = 27, 28

    def reset(self):
        self.reps = 0
        self.stage = None

    def process(self, landmarks):
        # Knee angle on both legs
        left_knee_angle = self.calculate_angle(
            self.get_point(landmarks, self.LEFT_HIP),
            self.get_point(landmarks, self.LEFT_KNEE),
            self.get_point(landmarks, self.LEFT_ANKLE),
        )
        right_knee_angle = self.calculate_angle(
            self.get_point(landmarks, self.RIGHT_HIP),
            self.get_point(landmarks, self.RIGHT_KNEE),
            self.get_point(landmarks, self.RIGHT_ANKLE),
        )

        # Use the leg the camera sees more clearly
        if landmarks[self.LEFT_KNEE].visibility >= landmarks[self.RIGHT_KNEE].visibility:
            knee_angle = left_knee_angle
            hip_i, knee_i, ankle_i, shoulder_i = self.LEFT_HIP, self.LEFT_KNEE, self.LEFT_ANKLE, self.LEFT_SHOULDER
        else:
            knee_angle = right_knee_angle
            hip_i, knee_i, ankle_i, shoulder_i = self.RIGHT_HIP, self.RIGHT_KNEE, self.RIGHT_ANKLE, self.RIGHT_SHOULDER

        # Back angle (shoulder-hip-knee): shows how far forward you lean
        back_angle = self.calculate_angle(
            self.get_point(landmarks, shoulder_i),
            self.get_point(landmarks, hip_i),
            self.get_point(landmarks, knee_i),
        )

        # Only count reps when hip, knee and ankle are clearly visible
        visible = (
            landmarks[hip_i].visibility >= self.MIN_VISIBILITY
            and landmarks[knee_i].visibility >= self.MIN_VISIBILITY
            and landmarks[ankle_i].visibility >= self.MIN_VISIBILITY
        )

        # REP COUNTING = two steps, both needed:
        #   1) knee bends below 100  -> stage becomes "down"
        #   2) knee straightens above 160 while stage is "down" -> +1 rep
        if visible:
            if knee_angle < self.DOWN_THRESHOLD:
                self.stage = "down"
            if knee_angle >= self.UP_THRESHOLD and self.stage == "down":
                self.stage = "up"
                self.reps += 1

        # Text status shown on screen
        if self.stage == "down":
            depth_status = "GOOD DEPTH" if knee_angle <= self.DOWN_THRESHOLD else "TOO HIGH"
        elif self.stage == "up":
            depth_status = "STANDING"
        else:
            depth_status = "N/A"

        return {
            "reps": self.reps,
            "knee_angle": int(knee_angle),
            "back_angle": int(back_angle),
            "depth_status": depth_status,
        }