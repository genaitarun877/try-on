import mediapipe as mp
import numpy as np

class PoseDetector:
    def __init__(self, static_image_mode=True, min_detection_confidence=0.5):
        self.mp_pose = mp.solutions.pose
        self.pose = self.mp_pose.Pose(
            static_image_mode=static_image_mode,
            min_detection_confidence=min_detection_confidence,
            model_complexity=2 # Highest accuracy model
        )

    def process(self, image_rgb):
        results = self.pose.process(image_rgb)
        if results.pose_landmarks:
            return results.pose_landmarks
        return None

    def get_landmarks_as_numpy(self, landmarks, image_shape):
        h, w, c = image_shape
        coords = []
        for lm in landmarks.landmark:
            cx, cy = int(lm.x * w), int(lm.y * h)
            coords.append([cx, cy, lm.z])
        return np.array(coords)
