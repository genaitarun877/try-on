import mediapipe as mp
import numpy as np

class FaceDetector:
    def __init__(self, static_image_mode=True, max_num_faces=1, min_detection_confidence=0.5):
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            static_image_mode=static_image_mode,
            max_num_faces=max_num_faces,
            refine_landmarks=True, # Critical for iris/detailed eye/ear points
            min_detection_confidence=min_detection_confidence
        )

    def process(self, image_rgb):
        results = self.face_mesh.process(image_rgb)
        if results.multi_face_landmarks:
            return results.multi_face_landmarks[0]
        return None
    
    def get_landmarks_as_numpy(self, landmarks, image_shape):
        h, w, c = image_shape
        coords = []
        for lm in landmarks.landmark:
            cx, cy = int(lm.x * w), int(lm.y * h)
            coords.append([cx, cy, lm.z])
        return np.array(coords)
