import numpy as np
import math

class FingerGeometry:
    """
    Calculates geometric properties of fingers from landmarks.
    MediaPipe Hand Landmarks:
    Index Finger: 5 (MCP), 6 (PIP), 7 (DIP), 8 (TIP)
    Middle Finger: 9 (MCP), 10 (PIP), 11 (DIP), 12 (TIP)
    Ring Finger: 13 (MCP), 14 (PIP), 15 (DIP), 16 (TIP)
    Pinky: 17 (MCP), 18 (PIP), 19 (DIP), 20 (TIP)
    """

    FINGER_MAP = {
        'index': [5, 6, 7, 8],
        'middle': [9, 10, 11, 12],
        'ring': [13, 14, 15, 16],
        'pinky': [17, 18, 19, 20]
    }

    @staticmethod
    def get_finger_vectors(landmarks_np, finger_name='ring'):
        """
        Returns the directional vector of the proximal phalanx (MCP -> PIP).
        This is where rings are typically worn.
        """
        indices = FingerGeometry.FINGER_MAP.get(finger_name)
        if not indices:
            raise ValueError(f"Unknown finger: {finger_name}")
        
        mcp = landmarks_np[indices[0]] # MCP joint
        pip = landmarks_np[indices[1]] # PIP joint
        
        # 3D Vector from MCP to PIP
        vector = pip - mcp 
        
        # Normalize
        norm = np.linalg.norm(vector)
        if norm == 0:
            return np.array([0, 1, 0]), 0
        
        direction = vector / norm
        length = norm
        
        return direction, length, mcp, pip

    @staticmethod
    def estimate_finger_radius(landmarks_np, finger_name='ring'):
        """
        Estimates finger radius based on distance between adjacent finger MCPs.
        This provides a relative scale without absolute depth.
        """
        # Heuristic: Width of a finger is roughly 1/3 to 1/4 distance between 
        # Index MCP (5) and Pinky MCP (17), divided by number of fingers? 
        # Better: Distance between neighbor MCPs (e.g., Middle(9) and Ring(13)).
        
        mcp_middle = landmarks_np[9]
        mcp_ring = landmarks_np[13]
        
        # Distance between knuckles
        knuckle_dist = np.linalg.norm(mcp_middle - mcp_ring)
        
        # Approximation: Finger diameter is ~0.8 * knuckle distance
        diameter = knuckle_dist * 0.8
        radius = diameter / 2.0
        
        return radius

    @staticmethod
    def calculate_transform_matrix(position, direction, up_vector=None):
        """
        Creates a 4x4 transformation matrix to place a ring.
        position: [x, y, z] center of the ring
        direction: [x, y, z] vector pointing along the finger
        """
        # Normalize direction (Z-axis of the ring)
        z_axis = direction / np.linalg.norm(direction)
        
        # 2. Determine X and Y axes
        # We need an "up" vector to fix rotation around the finger axis.
        # Use the palm normal or a general "up" (Y-axis) if not available.
        # Simple heuristic: Cross product with World Y or X.
        
        if up_vector is None:
            up_vector = np.array([0, 1, 0])
            if np.abs(np.dot(z_axis, up_vector)) > 0.9: # Parallel
                up_vector = np.array([1, 0, 0])
        
        x_axis = np.cross(up_vector, z_axis)
        x_axis = x_axis / np.linalg.norm(x_axis)
        
        y_axis = np.cross(z_axis, x_axis)
        
        # Construct Matrix
        mat = np.eye(4)
        mat[:3, 0] = x_axis
        mat[:3, 1] = y_axis
        mat[:3, 2] = z_axis
        mat[:3, 3] = position
        
        return mat
