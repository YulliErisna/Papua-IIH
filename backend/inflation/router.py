"""backend/inflation/router.py — Monitoring Harga Komoditas"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from backend.core.store import create, get_all, get_one, update, delete
from ai_engine.scoring.engine import score_commodity_inflation
from ai_engine.narrative.generator import narrative_commodity

router = APIRouter(prefix="/commodities", tags=["inflation"])

class CommodityIn(BaseModel):
    name: str
    region: str = ""
    price_last_month: float = 0
    price_current: float = 0
    production_volume: float = 0
    farmers_count: int = 0
    stock_available: float = 0
    unit: str = "kg"
    notes: str = ""

@router.get("")
async def list_commodities():
    items = get_all("commodities")
    result = []
    for c in items:
        scores = score_commodity_inflation(c)
        result.append({**c, "scores": scores})
    return {"total": len(result), "items": result}

@router.post("")
async def create_commodity(body: CommodityIn):
    data = body.model_dump()
    item = create("commodities", data)
    scores = score_commodity_inflation(item)
    narrative = narrative_commodity(item, scores)
    return {**item, "scores": scores, "ai_narrative": narrative}

@router.get("/{item_id}")
async def get_commodity(item_id: str):
    c = get_one("commodities", item_id)
    if not c: raise HTTPException(404, "Komoditas tidak ditemukan")
    scores = score_commodity_inflation(c)
    narrative = narrative_commodity(c, scores)
    return {**c, "scores": scores, "ai_narrative": narrative}

@router.put("/{item_id}")
async def update_commodity(item_id: str, body: CommodityIn):
    updated = update("commodities", item_id, body.model_dump())
    if not updated: raise HTTPException(404, "Komoditas tidak ditemukan")
    return {**updated, "scores": score_commodity_inflation(updated)}

@router.delete("/{item_id}")
async def delete_commodity(item_id: str):
    if not delete("commodities", item_id): raise HTTPException(404)
    return {"message": "Data komoditas berhasil dihapus"}
