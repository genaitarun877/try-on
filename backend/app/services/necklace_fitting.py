import numpy as np

class NecklaceFitter:
    def __init__(self):
        # Indices for MediaPipe Pose
        # 11: left_shoulder, 12: right_shoulder, 0: nose
        pass

    def fit_necklace(self, pose_landmarks_np):
        """
        Fits a necklace based on shoulders and neck position.
        Input: Pose Landmarks (N, 3)
        Output: transform_matrix (4x4), scale (float)
        """
        
        l_shoulder = pose_landmarks_np[11]
        r_shoulder = pose_landmarks_np[12]
        
        # 1. Center Point (Neck Base)
        # Midpoint of shoulders is roughly the base of the neck / clavicle center
        neck_base = (l_shoulder + r_shoulder) / 2.0
        
        # 2. Orientation
        # Vector from Right to Left shoulder = X axis of body
        shoulder_vec = l_shoulder - r_shoulder
        shoulder_width = np.linalg.norm(shoulder_vec)
        x_axis = shoulder_vec / shoulder_width
        
        # Y axis? 
        # Usually down the spine. We can use Nose(0) to NeckBase vector as "Up" (-Y)
        nose = pose_landmarks_np[0]
        neck_vec = nose - neck_base
        
        # Gram-Schmidt to orthogonalize 'neck_vec' against 'x_axis'
        # project neck_vec onto x_axis
        proj = np.dot(neck_vec, x_axis) * x_axis
        y_axis = neck_vec - proj 
        y_axis = y_axis / np.linalg.norm(y_axis)
        
        # Z axis is forward (cross product)
        z_axis = np.cross(x_axis, y_axis) 
        
        # Necklace coordinate system:
        # Standard: Y is Up, X is Left/Right? 
        # Let's assume model is: Z up (gravity opposite), Y forward?
        # WE DEFINE: Model's +Y is "Down" (Gravity), +Z is "Forward" (out of chest).
        # So Body X (Shoulder) -> Model X
        # Body -Y (Nose->Neck) -> Model -Y (Up) => Body Y (Neck->Nose) is Up.
        
        # Construct Matrix
        # Position: Slightly below neck base
        position = neck_base + (y_axis * -1.0 * (shoulder_width * 0.1)) 
        
        mat = np.eye(4)
        mat[:3, 0] = x_axis
        mat[:3, 1] = -y_axis # Model Y points Down? Adjust per model.
        mat[:3, 2] = z_axis
        mat[:3, 3] = position
        
        # 3. Scale
        # Fit to shoulder width?
        # Heuristic: Necklace width is ~50% of shoulder width
        scale = shoulder_width * 0.5 
        
        return mat, scale
