"""
backend/main.py — Papua-IIH v4 Hybrid Intelligence Platform
Manual Data Input + AI Analysis Engine
No external API dependencies.
Run: uvicorn backend.main:app --port 8000 --reload
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.projects.router import router as projects_router
from backend.regions.router import router as regions_router
from backend.inflation.router import router as inflation_router
from backend.forum.router import router as forum_router
from backend.adat.router import router as adat_router
from backend.ai_engine.router import router as ai_router

app = FastAPI(
    title="Papua-IIH API v4 — Hybrid Intelligence Platform",
    description="Manual Data Input + AI Analysis Engine. No external API dependencies.",
    version="4.0.0",
)

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

PREFIX = "/api/v1"
app.include_router(projects_router, prefix=PREFIX)
app.include_router(regions_router, prefix=PREFIX)
app.include_router(inflation_router, prefix=PREFIX)
app.include_router(forum_router, prefix=PREFIX)
app.include_router(adat_router, prefix=PREFIX)
app.include_router(ai_router, prefix=PREFIX)


@app.get("/health")
async def health():
    return {"status": "ok", "version": "4.0.0", "mode": "Hybrid Intelligence — Manual Input + AI Analysis"}

@app.get("/")
async def root():
    return {"name": "Papua-IIH API v4", "docs": "/docs", "health": "/health"}
