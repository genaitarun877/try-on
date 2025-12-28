from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .config import SETTINGS

app = FastAPI(
    title="Jewelry Virtual Try-On API",
    description="Production-grade 3D Jewelry Fitting Engine",
    version="1.0.0"
)

# CORS Setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Strict allow_origins in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from .api.routes import router as api_router
app.include_router(api_router, prefix=SETTINGS.API_V1_STR)

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "jewelry-tryon-backend"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
