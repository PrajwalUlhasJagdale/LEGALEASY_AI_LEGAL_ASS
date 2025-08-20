import subprocess
import sys
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from backend.routes import document # Your existing FastAPI routes
from backend.routes import bot # Your existing FastAPI routes
from backend.routes import ipc_lookup # Your existing FastAPI routes
from backend.routes import text # Your existing FastAPI routes

app = FastAPI()

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Limit in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve frontend static files
app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")

# Include API routes
# app.include_router(document_upload.router, prefix="/api", tags=["Document Upload"])

# 🚀 Launch all Streamlit apps on FastAPI startup
@app.on_event("startup")
def launch_streamlit_apps():
    """Start multiple Streamlit apps at different ports."""
    apps_to_launch = [
        ("backend/routes/document.py", 8501),
        ("backend/routes/text.py", 8502),
        ("backend/routes/ipc_lookup.py", 8503),
        ("backend/routes/bot.py", 8504)
    ]
    for app_path, port in apps_to_launch:
        subprocess.Popen([
            sys.executable, "-m", "streamlit", "run", app_path,
            "--server.port", str(port),
            "--server.headless", "true"
        ])
