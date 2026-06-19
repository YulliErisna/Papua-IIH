"""backend/regions/router.py — Digital Twin Wilayah"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from backend.core.store import create, get_all, get_one, update, delete
from ai_engine.scoring.engine import score_region
from ai_engine.narrative.generator import narrative_region

router = APIRouter(prefix="/regions", tags=["regions"])

class RegionIn(BaseModel):
    name: str
    population: int = 0
    area_km2: float = 0
    schools_count: int = 0
    health_facilities_count: int = 0
    electric_coverage_pct: float = 0
    internet_coverage_pct: float = 0
    road_paved_pct: float = 0
    ports_count: int = 0
    airports_count: int = 0
    umkm_count: int = 0
    commodity_production_capacity: float = 0
    main_commodity: str = ""
    notes: str = ""

@router.get("")
async def list_regions():
    regions = get_all("regions")
    result = []
    for r in regions:
        scores = score_region(r)
        result.append({**r, "scores": scores})
    return {"total": len(result), "items": result}

@router.post("")
async def create_region(body: RegionIn):
    data = body.model_dump()
    region = create("regions", data)
    scores = score_region(region)
    narrative = narrative_region(region, scores)
    return {**region, "scores": scores, "ai_narrative": narrative}

@router.get("/{region_id}")
async def get_region(region_id: str):
    r = get_one("regions", region_id)
    if not r: raise HTTPException(404, "Wilayah tidak ditemukan")
    scores = score_region(r)
    narrative = narrative_region(r, scores)
    return {**r, "scores": scores, "ai_narrative": narrative}

@router.put("/{region_id}")
async def update_region(region_id: str, body: RegionIn):
    updated = update("regions", region_id, body.model_dump())
    if not updated: raise HTTPException(404, "Wilayah tidak ditemukan")
    return {**updated, "scores": score_region(updated)}

@router.delete("/{region_id}")
async def delete_region(region_id: str):
    if not delete("regions", region_id): raise HTTPException(404, "Wilayah tidak ditemukan")
    return {"message": "Data wilayah berhasil dihapus"}
