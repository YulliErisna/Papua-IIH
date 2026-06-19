"""backend/ai_engine/router.py — Executive Command Center & AI Analysis"""
from fastapi import APIRouter
from backend.core.store import get_all
from ai_engine.scoring.engine import compute_integrated_iri, score_investment_readiness, score_region, score_community_equity, score_commodity_inflation
from ai_engine.narrative.generator import narrative_executive_summary
from datetime import datetime

router = APIRouter(prefix="/ai", tags=["ai-engine"])

@router.get("/executive-summary")
async def executive_summary():
    projects = get_all("projects")
    regions = get_all("regions")
    commodities = get_all("commodities")
    adat_records = get_all("adat_records")
    forum = get_all("forum_activities")

    iri_data = compute_integrated_iri({
        "projects": projects, "regions": regions,
        "commodities": commodities, "adat_records": adat_records,
    })
    narrative = narrative_executive_summary(iri_data, datetime.now().strftime("%d %B %Y"))

    # Top performing regions
    region_ranked = sorted(
        [{"name": r.get("name",""), **score_region(r)} for r in regions],
        key=lambda x: x["overall_readiness"], reverse=True
    )

    # Projects by assessment
    proj_by_status = {"Layak Ditawarkan": 0, "Perlu Perbaikan": 0, "Risiko Tinggi": 0}
    for p in projects:
        s = score_investment_readiness(p)
        k = s.get("assessment","Perlu Perbaikan")
        proj_by_status[k] = proj_by_status.get(k, 0) + 1

    # Commodity risk summary
    high_risk_commodities = []
    for c in commodities:
        s = score_commodity_inflation(c)
        if s.get("risk_level") == "Tinggi":
            high_risk_commodities.append({"name": c.get("name",""), **s})

    return {
        "computed_at": datetime.now().isoformat(),
        "iri": iri_data,
        "narrative": narrative,
        "region_ranking": region_ranked[:7],
        "projects_summary": proj_by_status,
        "high_risk_commodities": high_risk_commodities,
        "forum_activities_count": len(forum),
        "total_data": {
            "projects": len(projects), "regions": len(regions),
            "commodities": len(commodities), "adat": len(adat_records), "forum": len(forum),
        },
    }

@router.get("/insights")
async def ai_insights():
    """Generate AI insights dari semua data yang ada"""
    projects = get_all("projects")
    regions = get_all("regions")
    commodities = get_all("commodities")

    insights = []

    # Project insights
    ready_projects = [p for p in projects if score_investment_readiness(p)["assessment"] == "Layak Ditawarkan"]
    if ready_projects:
        insights.append({
            "type": "opportunity", "icon": "bi-graph-up-arrow",
            "title": f"{len(ready_projects)} Proyek Siap Investasi",
            "detail": f"Proyek {', '.join([p.get('name','') for p in ready_projects[:2]])} layak segera ditawarkan kepada investor.",
            "action": "Buka Marketplace",
        })

    # Region insights
    priority_regions = [r for r in regions if score_region(r)["overall_readiness"] < 40]
    if priority_regions:
        insights.append({
            "type": "warning", "icon": "bi-geo-alt-fill",
            "title": f"{len(priority_regions)} Wilayah Perlu Perhatian",
            "detail": f"{', '.join([r.get('name','') for r in priority_regions[:3]])} memerlukan prioritas pembangunan infrastruktur.",
            "action": "Lihat Digital Twin",
        })

    # Commodity insights
    risky = [c for c in commodities if score_commodity_inflation(c).get("risk_level") == "Tinggi"]
    if risky:
        insights.append({
            "type": "danger", "icon": "bi-exclamation-triangle-fill",
            "title": f"Kenaikan Harga {risky[0].get('name','')}",
            "detail": "Diperlukan intervensi stabilisasi harga oleh pemerintah daerah.",
            "action": "Buka Monitoring Inflasi",
        })

    if not insights:
        insights.append({
            "type": "info", "icon": "bi-info-circle",
            "title": "Mulai Input Data",
            "detail": "Masukkan data proyek, wilayah, dan komoditas untuk mendapatkan analisis AI yang komprehensif.",
            "action": "Mulai Sekarang",
        })

    return {"insights": insights, "generated_at": datetime.now().isoformat()}
