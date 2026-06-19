"""backend/projects/router.py — Marketplace Proyek Investasi"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from backend.core.store import create, get_all, get_one, update, delete
from ai_engine.scoring.engine import score_investment_readiness, score_environmental_risk
from ai_engine.narrative.generator import narrative_project

router = APIRouter(prefix="/projects", tags=["projects"])


class ProjectIn(BaseModel):
    name: str
    regency: str
    sector: str
    investment_value: float = 0
    area_ha: float = 0
    annual_production: float = 0
    workers_needed: int = 0
    land_status: str = "proses"          # tersedia | proses | belum tersedia
    adat_status: str = "proses konsultasi"  # disetujui | proses konsultasi | belum disetujui
    infrastructure_readiness_pct: float = 0
    description: str = ""
    photo_url: str = ""


@router.get("")
async def list_projects():
    projects = get_all("projects")
    result = []
    for p in projects:
        scores = score_investment_readiness(p)
        env = score_environmental_risk(p)
        result.append({**p, "scores": scores, "env_risk": env})
    return {"total": len(result), "items": result}


@router.post("")
async def create_project(body: ProjectIn):
    data = body.model_dump()
    project = create("projects", data)
    scores = score_investment_readiness(project)
    env = score_environmental_risk(project)
    narrative = narrative_project(project, scores, env)
    return {**project, "scores": scores, "env_risk": env, "ai_narrative": narrative}


@router.get("/{project_id}")
async def get_project(project_id: str):
    p = get_one("projects", project_id)
    if not p:
        raise HTTPException(404, "Proyek tidak ditemukan")
    scores = score_investment_readiness(p)
    env = score_environmental_risk(p)
    narrative = narrative_project(p, scores, env)
    return {**p, "scores": scores, "env_risk": env, "ai_narrative": narrative}


@router.put("/{project_id}")
async def update_project(project_id: str, body: ProjectIn):
    updated = update("projects", project_id, body.model_dump())
    if not updated:
        raise HTTPException(404, "Proyek tidak ditemukan")
    scores = score_investment_readiness(updated)
    env = score_environmental_risk(updated)
    return {**updated, "scores": scores, "env_risk": env}


@router.delete("/{project_id}")
async def delete_project(project_id: str):
    if not delete("projects", project_id):
        raise HTTPException(404, "Proyek tidak ditemukan")
    return {"message": "Proyek berhasil dihapus"}
