import numpy as np

class EarringFitter:
    def __init__(self):
        # Face Mesh Landmarks
        # Left Ear Lobe area: roughly 177, 132... (MediaPipe specific indices need verification)
        # Right Ear Lobe area: roughly 401, 361...
        # Using simplified indices or bounding box of ear region if specific semantic index unavailable.
        # Common Lobe Landmarks: Left(177), Right(401)
        pass

    def fit_earring(self, face_landmarks_np, side='left'):
        """
        Fits earring to ear lobe.
        """
        # Hardcoded MediaPipe Mesh Indices for Ear Lobes
        if side == 'left':
            lobe_idx = 177 
            upper_ear_idx = 10 # Rough top of ear? 
            # Vector pointing OUT from face?
            # 234 is cheek/side face
            face_side_idx = 234
        else:
            lobe_idx = 401
            face_side_idx = 454
            
        lobe = face_landmarks_np[lobe_idx]
        face_side = face_landmarks_np[face_side_idx]
        
        # 1. Position
        position = lobe
        
        # 2. Orientation
        # Earring should hang down (Gravity = Y globally in image space?)
        # Or align with head tilt?
        # "Dangle" earrings follow gravity. "Studs" follow head normal.
        # Let's implement Dangling logic first (Global -Y is Down).
        
        # Actually in 3D, we want it to rotate with head YAW but stay vertical in PITCH/ROLL?
        # Simplest: Align -Y with Image Y (down). Align Z with Head Forward?
        
        # Use nose(1) and face_side to determine face normal?
        nose = face_landmarks_np[1]
        
        # Vector from center to side
        out_vec = face_side - nose
        out_vec = out_vec / np.linalg.norm(out_vec)
        
        # Down Vector (Image Y essentially)
        # Check Chin (152) vs Forehead (10)
        forehead = face_landmarks_np[10]
        chin = face_landmarks_np[152]
        head_vertical = chin - forehead
        head_vertical = head_vertical / np.linalg.norm(head_vertical)
        
        # Coordinate System
        y_axis = head_vertical # Down along face
        z_axis = np.cross(out_vec, y_axis) # Forward/Back?
        x_axis = out_vec # Out to side
        
        mat = np.eye(4)
        mat[:3, 0] = x_axis
        mat[:3, 1] = y_axis
        mat[:3, 2] = z_axis
        mat[:3, 3] = position
        
        # 3. Scale
        # Relative to face height
        face_height = np.linalg.norm(chin - forehead)
        scale = face_height * 0.1 # Earring is ~10% face height?
        
        return mat, scale
