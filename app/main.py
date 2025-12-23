from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from app.core.config import Config
from app.api.routes import router as api_router

app = FastAPI(title="Universal Agentic Blog Automation", version="1.0.0")

app.include_router(api_router, prefix="/api/v1")

# Mount static files for simple frontend
import os
static_dir = os.path.join(os.getcwd(), "app", "static")
if not os.path.exists(static_dir):
    os.makedirs(static_dir)
app.mount("/static", StaticFiles(directory=static_dir), name="static")

@app.get("/")
def read_root():
    return FileResponse(os.path.join(static_dir, "index.html")) if os.path.exists(os.path.join(static_dir, "index.html")) else {"status": "active", "message": "API is running. Visit /docs"}

