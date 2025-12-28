import os
import trimesh
import pyrender
import numpy as np
import cv2
from ..config import SETTINGS

class RenderService:
    def __init__(self, width=640, height=480):
        self.width = width
        self.height = height
        # Offscreen Renderer
        # Note: EGL might fail on some Windows setups without proper drivers.
        # Fallback to osmesa or pyglet if needed.
        self.renderer = pyrender.OffscreenRenderer(viewport_width=width, viewport_height=height)
        
    def load_mesh(self, category, filename):
        path = os.path.join(SETTINGS.ASSETS_DIR, category, filename)
        if not os.path.exists(path):
            raise FileNotFoundError(f"Asset not found: {path}")
        return trimesh.load(path)

    def render(self, mesh_trimesh, transform_matrix, scale, background_image=None):
        """
        Renders the mesh with the given transform and scale.
        Returns: Composited Image (RGB)
        """
        # 1. Prepare Scene
        scene = pyrender.Scene(bg_color=[0,0,0,0], ambient_light=[0.3, 0.3, 0.3])
        
        # 2. Add Mesh
        # Apply scaling to the mesh matrix directly or use node scaling
        mesh = pyrender.Mesh.from_trimesh(mesh_trimesh)
        
        # Construct Node with Transform
        # Apply scale to the transform matrix
        # transform_matrix contains rotation/translation.
        # Scale is uniform. 
        # S = diag(s, s, s, 1)
        # Final M = T * S
        
        s_mat = np.eye(4)
        s_mat[0,0] = scale
        s_mat[1,1] = scale
        s_mat[2,2] = scale
        
        final_pose = np.dot(transform_matrix, s_mat)
        
        node = pyrender.Node(mesh=mesh, matrix=final_pose)
        scene.add_node(node)
        
        # 3. Add Camera
        # Create an orthographic or perspective camera matching the image
        # Using simplified orthographic for now, but Perspective is better for realism.
        # Set FOV approx 60 deg?
        camera = pyrender.PerspectiveCamera(yfov=np.pi / 3.0, aspectRatio=self.width/self.height)
        # Place camera at Origin looking at -Z?
        # Actually our computed transforms are likely in "Image Space" (pixels).
        # To compatibility with Pyrender, we need to map Pixel Space -> World Space
        # OR set up an Orthographic camera covering the pixel dimensions.
        
        # METHOD B: Orthographic Camera covering 0..W, 0..H
        # We want (0,0) to be top-left.
        # Pyrender camera default looks down -Z. +Y is up.
        # We need to rotate camera 180 deg around X to make +Y down? 
        # Or just construct view matrix manually.
        
        # FIX: Set zfar to a large value to ensure we don't clip the object at Z=0
        camera = pyrender.OrthographicCamera(xmag=self.width/2, ymag=self.height/2, zfar=2000.0)
        
        # Camera Pose:
        c_pose = np.eye(4)
        c_pose[0, 3] = self.width / 2
        c_pose[1, 3] = self.height / 2
        c_pose[2, 3] = 500 # Camera is 500 units away from Z=0 plane
        
        scene.add(camera, pose=c_pose)
        
        # Ensure mesh is double sided to avoid culling issues
        for node in scene.nodes:
            if node.mesh:
                for prim in node.mesh.primitives:
                    prim.material.doubleSided = True
        
        # 4. Light
        # Add a Point light at camera
        light = pyrender.PointLight(color=[1.0, 1.0, 1.0], intensity=200000.0) # High intensity for non-physical
        scene.add(light, pose=c_pose)
        
        # 5. Render
        color, depth = self.renderer.render(scene, flags=pyrender.RenderFlags.RGBA)
        
        return color, depth

    def composite(self, original_img, rendered_img, depth_map, occlusion_mask=None):
        """
        Composites projected jewelry onto original image.
        """
        # rendered_img is RGBA
        # original_img is RGB
        
        # Resize rendered to match if slightly off (shouldn't be)
        if rendered_img.shape[:2] != original_img.shape[:2]:
            rendered_img = cv2.resize(rendered_img, (original_img.shape[1], original_img.shape[0]))
            
        alpha = rendered_img[:, :, 3] / 255.0
        color = rendered_img[:, :, :3]
        
        # Occlusion Layer
        # If occlusion_mask exists (1 = Body Part, 0 = Background), 
        # we mask out jewelry where Z_body < Z_jewelry.
        # For now, simple masking:
        if occlusion_mask is not None:
            # Expand mask
             alpha = alpha * (1 - occlusion_mask)
             
        # Blend
        for c in range(3):
            original_img[:, :, c] = (1.0 - alpha) * original_img[:, :, c] + alpha * color[:, :, c]
            
        return original_img
