"""backend/adat/router.py — Hak Ulayat & Community Equity"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from backend.core.store import create, get_all, get_one, update, delete
from ai_engine.scoring.engine import score_community_equity
from ai_engine.narrative.generator import narrative_adat

router = APIRouter(prefix="/adat", tags=["adat"])

class AdatIn(BaseModel):
    territory_name: str
    community_name: str = ""
    household_count: int = 0
    area_ha: float = 0
    managed_commodities: str = ""
    community_equity_pct: float = 0
    consent_status: str = "proses konsultasi"
    musyawarah_result: str = ""
    community_support_pct: float = 50
    conflict_potential: str = "rendah"
    notes: str = ""

@router.get("")
async def list_adat():
    items = get_all("adat_records")
    result = []
    for a in items:
        scores = score_community_equity(a)
        result.append({**a, "scores": scores})
    return {"total": len(result), "items": result}

@router.post("")
async def create_adat(body: AdatIn):
    data = body.model_dump()
    item = create("adat_records", data)
    scores = score_community_equity(item)
    narrative = narrative_adat(item, scores)
    return {**item, "scores": scores, "ai_narrative": narrative}

@router.get("/{item_id}")
async def get_adat(item_id: str):
    a = get_one("adat_records", item_id)
    if not a: raise HTTPException(404)
    scores = score_community_equity(a)
    narrative = narrative_adat(a, scores)
    return {**a, "scores": scores, "ai_narrative": narrative}

@router.put("/{item_id}")
async def update_adat(item_id: str, body: AdatIn):
    updated = update("adat_records", item_id, body.model_dump())
    if not updated: raise HTTPException(404)
    return {**updated, "scores": score_community_equity(updated)}

@router.delete("/{item_id}")
async def delete_adat(item_id: str):
    if not delete("adat_records", item_id): raise HTTPException(404)
    return {"message": "Data adat berhasil dihapus"}
