import mediapipe as mp
import numpy as np
import cv2

class HandDetector:
    def __init__(self, static_image_mode=True, max_num_hands=1, min_detection_confidence=0.5):
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=static_image_mode,
            max_num_hands=max_num_hands,
            min_detection_confidence=min_detection_confidence
        )
    
    def process(self, image_rgb):
        """
        Input: RGB image (numpy array)
        Output: List of hand landmarks or None
        """
        results = self.hands.process(image_rgb)
        if results.multi_hand_landmarks:
            return results.multi_hand_landmarks[0] # Return primary hand
        return None

    def get_landmarks_as_numpy(self, landmarks, image_shape):
        """Convert normalized landmarks to pixel coordinates (x, y, z)"""
        h, w, c = image_shape
        coords = []
        for lm in landmarks.landmark:
            cx, cy = int(lm.x * w), int(lm.y * h)
            # z is relative depth. To match pixel space vectors, we should scale it too.
            # MediaPipe Z is roughly same scale as X. So scale by Width.
            cz = lm.z * w 
            coords.append([cx, cy, cz]) 
        return np.array(coords)
