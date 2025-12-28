from fastapi import APIRouter, UploadFile, File, Form, HTTPException
import cv2
import numpy as np
import base64
from ..services.hand_detection import HandDetector
from ..services.ring_fitting import RingFitter
from ..services.rendering import RenderService

router = APIRouter()

# Instantiate Services
hand_detector = HandDetector()
ring_fitter = RingFitter()
# RenderService instantiation might need to happen per-request or globally depending on thread safety
# Pyrender offscreen can be tricky with threads. 
# Global for now.
render_service = RenderService(width=640, height=480) # Default, will resize

@router.post("/try-on/ring")
async def try_on_ring(
    file: UploadFile = File(...), 
    ring_id: str = Form(...),
    finger: str = Form("ring")
):
    # 1. Read Image
    contents = await file.read()
    nparr = np.frombuffer(contents, np.uint8)
    image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    original_h, original_w = image.shape[:2]
    
    # Resize RenderService if needed (expensive, better to keep fixed or pool)
    # For MVP, we'll re-init render service if dims change dramatically?
    # Or just resize image to standard working res (e.g. 1024x1024)
    
    image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    
    # 2. Detect Hands
    landmarks = hand_detector.process(image_rgb)
    if not landmarks:
        raise HTTPException(status_code=400, detail="No hand detected")
        
    lm_np = hand_detector.get_landmarks_as_numpy(landmarks, image.shape)
    
    # 3. Fit Geometry
    try:
        transform, scale = ring_fitter.fit_ring(lm_np, finger_name=finger)
    except Exception as e:
         raise HTTPException(status_code=500, detail=f"Fitting failed: {str(e)}")

    # 4. Render
    try:
        # custom loading
        # Ensure 'ring_id' is safe path
        safe_id = "".join([c for c in ring_id if c.isalpha() or c.isdigit() or c in ['_', '-']])
        filename = f"{safe_id}.glb"
        
        # Check if file exists, else fallback to procedural
        try:
             mesh = render_service.load_mesh('rings', filename)
        except FileNotFoundError:
             # Fallback to procedural if specific ID missing, or try default
             mesh = render_service.load_mesh('rings', 'default_ring.glb')
             
    except Exception as e:
         print(f"Asset loading failed: {e}. Using procedural fallback.")
         # Fallback procedural
         import trimesh
         mesh = trimesh.creation.annulus(r_min=0.8, r_max=1.0, height=0.5)
         mesh.visual.vertex_colors = [255, 0, 0, 255] # Red error ring
    
    # Update RenderService viewport to match image?
    # Or just project correctly.
    # Re-init renderer is safest for varying sizes for now
    renderer = RenderService(width=original_w, height=original_h)
    
    rendered_color, depth = renderer.render(mesh, transform, scale)
    
    # 5. Composite
    # Generate simple occlusion mask? (e.g. segmentation of the finger overlaying the ring back)
    # Skip for MVP step 1
    final_image = renderer.composite(image, rendered_color, depth)
    
    # 6. Return
    # Debug: Save images
    cv2.imwrite("debug_input.jpg", image)
    cv2.imwrite("debug_render.png", rendered_color)
    cv2.imwrite("debug_composite.jpg", final_image)
    
    _, encoded_img = cv2.imencode('.jpg', final_image)
    b64_str = base64.b64encode(encoded_img).decode('utf-8')
    
    return {
        "status": "success",
        "image_data": f"data:image/jpeg;base64,{b64_str}",
        "debug_info": {
            "scale": scale,
            "finger": finger
        }
    }
