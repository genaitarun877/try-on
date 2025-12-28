import numpy as np
from .finger_geometry import FingerGeometry

class RingFitter:
    def __init__(self):
        pass

    def fit_ring(self, landmarks_np, finger_name='ring'):
        """
        Calculates the 4x4 Model Matrix to place a ring on the specified finger.
        Input: Landmarks (N, 3) in pixel coordinates.
        Output: 
            - transform_matrix (4x4)
            - scale (float)
        """
        # 1. Get Finger Vector (MCP -> PIP)
        direction, length, mcp, pip = FingerGeometry.get_finger_vectors(landmarks_np, finger_name)
        
        # 2. Determine Ring Position
        # Place it at 30% along the phalanx (closer to MCP)
        # Or specifically calculate the "ring spot"
        t = 0.35 
        position = mcp + direction * (length * t)
        
        # 3. Estimate Scale
        # Get radius in pixels
        radius = FingerGeometry.estimate_finger_radius(landmarks_np, finger_name)
        
        # Ring 3D models are usually normalized to unit diameter or specific mm size.
        # We need a scale factor to match the estimated pixel radius.
        # Assuming Base Ring Model has internal radius = 1 unit.
        scale_factor = radius 
        
        # 4. Calculate Orientation
        # For 'Up' vector, usually the normal of the palm is best.
        # We can approx palm normal using wrist(0), index_mcp(5), pinky_mcp(17)
        wrist = landmarks_np[0]
        index_mcp = landmarks_np[5]
        pinky_mcp = landmarks_np[17]
        
        v1 = index_mcp - wrist
        v2 = pinky_mcp - wrist
        palm_normal = np.cross(v1, v2)
        palm_normal = palm_normal / np.linalg.norm(palm_normal)
        
        # Note: Ring's "up" might need to match the finger's "top" surface.
        # The cross product above gives palm normal (roughly perpendicular to palm).
        # We want the ring's Y axis (top stone) to likely align with the back of the hand.
        # Back of hand normal is roughly -palm_normal.
        
        transform = FingerGeometry.calculate_transform_matrix(position, direction, up_vector=-palm_normal)
        
        return transform, scale_factor
