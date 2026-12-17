import math
from abc import ABC, abstractmethod


# A "parent" class. Every exercise detector will inherit from it,
# so the angle code is written once and reused five times.
class BaseExercise(ABC):
    def __init__(self):
        self.reps = 0        # how many reps counted so far
        self.stage = None    # "up" or "down" (used to count a rep correctly)

    # Angle at point b, formed by the lines b->a and b->c.
    # Example: a=hip, b=knee, c=ankle gives the KNEE angle.
    def calculate_angle(self, a, b, c):
        # Two arrows starting at b
        ax, ay = a[0] - b[0], a[1] - b[1]
        cx, cy = c[0] - b[0], c[1] - b[1]

        # Dot product and lengths: standard maths for the angle between arrows
        dot = ax * cx + ay * cy
        mag_a = math.sqrt(ax ** 2 + ay ** 2)
        mag_c = math.sqrt(cx ** 2 + cy ** 2)

        if mag_a * mag_c == 0:   # avoid dividing by zero
            return 0.0

        # clamp between -1 and 1 so rounding errors can't crash acos
        cos_angle = max(-1.0, min(1.0, dot / (mag_a * mag_c)))
        return math.degrees(math.acos(cos_angle))

    # MediaPipe gives each point x, y (0 to 1 across the image). We only need x and y.
    def get_point(self, landmarks, idx):
        p = landmarks[idx]
        return (p.x, p.y)

    # Each exercise MUST define these two functions
    @abstractmethod
    def process(self, landmarks):
        pass

    @abstractmethod
    def reset(self):
        pass