# Medical Management System
# backend/app/main.py

from fastapi import FastAPI  # type: ignore[import-not-found]
from fastapi.middleware.cors import CORSMiddleware  # type: ignore[import-not-found]

from .api.v1.router import api_router  # type: ignore[import-not-found]

app = FastAPI(
    title="Medical Management System API",
    description="REST API for Medical Management System",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Content-Type", "Authorization"],
)

app.include_router(
    api_router,
    prefix="/api/v1"
)

@app.get("/")
def root():
    return {
        "success": True,
        "message": "Medical Management API is running"
    }

@app.get("/health")
def health_check():
    return {
        "success": True,
        "status": "healthy"
    }
