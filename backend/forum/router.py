"""backend/forum/router.py — Forum FAH-PB"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from backend.core.store import create, get_all, get_one, update, delete

router = APIRouter(prefix="/forum", tags=["forum"])

class ActivityIn(BaseModel):
    name: str
    date: str = ""
    location: str = ""
    stakeholders: str = ""
    objective: str = ""
    participants_count: int = 0
    meeting_result: str = ""
    follow_up: str = ""
    status: str = "Direncanakan"  # Direncanakan | Berjalan | Selesai | Ditunda

@router.get("")
async def list_activities():
    items = get_all("forum_activities")
    return {"total": len(items), "items": items}

@router.post("")
async def create_activity(body: ActivityIn):
    data = body.model_dump()
    item = create("forum_activities", data)
    # Simple AI analysis
    urgency = "Tinggi" if body.follow_up and len(body.follow_up) > 20 else "Sedang"
    item["ai_analysis"] = {
        "urgency": urgency,
        "action_items": _extract_actions(body.follow_up),
        "summary": f"Kegiatan '{body.name}' di {body.location} melibatkan {body.participants_count} peserta. {body.objective}",
        "recommendation": f"Tindak lanjut utama: {body.follow_up[:100]}..." if len(body.follow_up) > 100 else body.follow_up,
    }
    return item

def _extract_actions(follow_up: str) -> list[str]:
    if not follow_up: return []
    sentences = [s.strip() for s in follow_up.replace(';','.').split('.') if s.strip()]
    return sentences[:5]

@router.get("/{item_id}")
async def get_activity(item_id: str):
    a = get_one("forum_activities", item_id)
    if not a: raise HTTPException(404)
    return a

@router.put("/{item_id}")
async def update_activity(item_id: str, body: ActivityIn):
    updated = update("forum_activities", item_id, body.model_dump())
    if not updated: raise HTTPException(404)
    return updated

@router.delete("/{item_id}")
async def delete_activity(item_id: str):
    if not delete("forum_activities", item_id): raise HTTPException(404)
    return {"message": "Kegiatan berhasil dihapus"}
