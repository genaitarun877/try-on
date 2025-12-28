import numpy as np

class BangleFitter:
    def __init__(self):
        # MediaPipe Pose: 
        # 15: left_wrist, 17: left_pinky, 19: left_index (Hand)
        # 13: left_elbow
        pass

    def fit_bangle(self, pose_landmarks_np, side='left'):
        """
        Fits a bangle on the wrist.
        Input: Pose landmarks
        """
        if side == 'left':
            wrist_idx = 15
            elbow_idx = 13
            # Hand indices to help orientation?
            index_idx = 19
        else:
            wrist_idx = 16
            elbow_idx = 14
            index_idx = 20
            
        wrist = pose_landmarks_np[wrist_idx]
        elbow = pose_landmarks_np[elbow_idx]
        fingers = pose_landmarks_np[index_idx]
        
        # 1. Axis (Forearm)
        forearm_vec = wrist - elbow
        forearm_len = np.linalg.norm(forearm_vec)
        if forearm_len == 0: return np.eye(4), 1.0
        
        z_axis = forearm_vec / forearm_len # Looking down the arm
        
        # 2. Position
        # Slightly up from wrist joint towards elbow to avoid covering hand
        position = wrist - (z_axis * (forearm_len * 0.1))
        
        # 3. Orientation
        # Need "Up" vector. Use wrist->finger vector to find "top" of arm
        hand_vec = fingers - wrist
        
        # Orthogonalize
        proj = np.dot(hand_vec, z_axis) * z_axis
        y_axis = hand_vec - proj
        norm_y = np.linalg.norm(y_axis)
        if norm_y > 0:
            y_axis = y_axis / norm_y
        else:
            y_axis = np.array([0,1,0]) # Fallback
            
        x_axis = np.cross(y_axis, z_axis)
        
        mat = np.eye(4)
        mat[:3, 0] = x_axis
        mat[:3, 1] = y_axis
        mat[:3, 2] = z_axis
        mat[:3, 3] = position
        
        # 4. Scale
        # Wrist width? 
        # Heuristic: Wrist width is approx 20-25% of forearm length? 
        # Or relative to distance between wrist & index?
        hand_len = np.linalg.norm(hand_vec)
        radius = hand_len * 0.35 # Rough guess
        scale = radius # Assuming model has unit radius
        
        return mat, scale
