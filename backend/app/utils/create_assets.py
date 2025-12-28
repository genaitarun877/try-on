import trimesh
import numpy as np
import os

ASSETS_DIR = "../../assets"
RINGS_DIR = os.path.join(ASSETS_DIR, "rings")
os.makedirs(RINGS_DIR, exist_ok=True)

def create_gold_ring():
    # 1. Gold Band (Torus)
    # Major radius = 10mm (20mm diameter finger), Minor radius = 1.5mm (thickness)
    # Scaled to unit roughly: Inner radius ~1.0
    # Let's say inner_radius = 1.0. 
    # tube_radius = 0.15
    # major_radius = 1.0 + 0.15 = 1.15
    
    band = trimesh.creation.torus(major_radius=1.15, minor_radius=0.15, sections=64)
    
    # Gold Color (RGBA)
    band.visual.vertex_colors = [255, 215, 0, 255] 
    
    # 2. Diamond (Icosahedron or similar)
    diamond = trimesh.creation.icosahedron()
    diamond.apply_scale(0.4)
    
    # Move diamond to top of ring
    # Top is +Y? depends on orientation. Torus lies in XY plane by default.
    # We want diamond at (1.15 + 0.15, 0, 0)?
    # Let's check torus orientation. Usually centered at 0,0,0, in XY plane.
    # Top point is (major_radius, 0, 0).
    
    diamond_pos = np.array([1.3, 0, 0]) 
    diamond_trans = np.eye(4)
    diamond_trans[:3, 3] = diamond_pos
    diamond.apply_transform(diamond_trans)
    
    # Diamond Color (White/Blueish)
    diamond.visual.vertex_colors = [200, 240, 255, 220] # Semi-transparentish visual
    
    # Combine
    ring = trimesh.util.concatenate([band, diamond])
    
    # Export
    filepath = os.path.join(RINGS_DIR, "default_ring.glb")
    ring.export(filepath)
    print(f"Created {filepath}")

if __name__ == "__main__":
    create_gold_ring()
