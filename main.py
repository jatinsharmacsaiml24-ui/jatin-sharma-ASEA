import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from backend.routes import router as api_router

app = FastAPI(title="Personal Expense Tracker API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)

# Non‑prefixed health endpoint required by integration tests
@app.get("/health", response_model=dict, include_in_schema=False)
async def root_health_check():
    """Return health status for the `/health` endpoint (no `/api` prefix)."""
    return {"status": "healthy"}

# Mount static files if frontend directory exists
frontend_dir = os.path.join(os.path.dirname(__file__), "frontend")
if os.path.isdir(frontend_dir):
    app.mount("/static", StaticFiles(directory=frontend_dir), name="static")

# Serve index.html at root
@app.get("/")
async def read_index():
    if os.path.isdir(frontend_dir):
        index_path = os.path.join(frontend_dir, "index.html")
        if os.path.isfile(index_path):
            return FileResponse(index_path)
    return {"message": "API is running"}
