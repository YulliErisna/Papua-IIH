"""
ai_engine/scoring/engine.py

Papua-IIH Hybrid Intelligence — Scoring Engine
Menghitung semua indeks dan skor dari data manual yang diinput pengguna.
Tidak bergantung pada API eksternal apapun.
"""
from __future__ import annotations
import math
from datetime import datetime, timezone


# ─── PROJECT SCORING ───────────────────────────────────────────────────────

def score_investment_readiness(project: dict) -> dict:
    """
    Hitung Investment Readiness Score dari data proyek (0-100).
    Input: dict dari form Marketplace.
    """
    scores = {}

    # 1. Land & Permit Readiness (25%)
    land = project.get("land_status", "")
    land_score = {"tersedia": 100, "proses": 55, "belum tersedia": 20}.get(land, 30)
    scores["land_score"] = land_score

    # 2. Adat/Social Acceptance (25%)
    adat = project.get("adat_status", "")
    adat_score = {"disetujui": 100, "proses konsultasi": 55, "belum disetujui": 15}.get(adat, 30)
    scores["adat_score"] = adat_score

    # 3. Infrastructure Readiness (20%)
    infra_pct = min(100, max(0, float(project.get("infrastructure_readiness_pct", 0) or 0)))
    scores["infra_score"] = infra_pct

    # 4. Economic Potential (15%)
    investment = float(project.get("investment_value", 0) or 0)
    workers = int(project.get("workers_needed", 0) or 0)
    production = float(project.get("annual_production", 0) or 0)
    # Normalize: larger = better (capped at 100)
    econ_score = min(100, (
        (min(investment, 500_000_000_000) / 500_000_000_000) * 40 +
        (min(workers, 5000) / 5000) * 30 +
        (min(production, 10000) / 10000) * 30
    ))
    scores["economic_score"] = round(econ_score, 1)

    # 5. Data Completeness (15%)
    required_fields = ["name", "regency", "sector", "investment_value", "workers_needed",
                       "land_status", "adat_status", "description"]
    filled = sum(1 for f in required_fields if project.get(f))
    completeness = (filled / len(required_fields)) * 100
    scores["completeness_score"] = round(completeness, 1)

    overall = (
        land_score * 0.25 +
        adat_score * 0.25 +
        infra_pct * 0.20 +
        econ_score * 0.15 +
        completeness * 0.15
    )
    scores["overall"] = round(overall, 1)
    scores["assessment"] = (
        "Layak Ditawarkan" if overall >= 70 else
        "Perlu Perbaikan" if overall >= 45 else
        "Risiko Tinggi"
    )
    scores["assessment_color"] = (
        "success" if overall >= 70 else
        "warning" if overall >= 45 else
        "danger"
    )
    return scores


def score_environmental_risk(project: dict) -> dict:
    """Hitung Environmental Risk Score (0-100, makin tinggi makin berisiko)."""
    sector = project.get("sector", "").lower()
    area = float(project.get("area_ha", 0) or 0)
    # Sektor dengan risiko lebih tinggi
    base_risk = {
        "perikanan": 25, "pertanian": 35, "kehutanan": 55,
        "pariwisata": 20, "energi": 45, "industri": 60, "pertambangan": 80,
    }.get(sector, 40)
    # Area besar = risiko lebih tinggi
    area_factor = min(20, area / 500)
    risk = min(100, base_risk + area_factor)
    return {
        "risk_score": round(risk, 1),
        "risk_level": "Tinggi" if risk >= 65 else "Sedang" if risk >= 40 else "Rendah",
        "risk_color": "danger" if risk >= 65 else "warning" if risk >= 40 else "success",
    }


# ─── REGION SCORING ────────────────────────────────────────────────────────

def score_region(region: dict) -> dict:
    """
    Hitung indeks wilayah dari data manual Digital Twin.
    """
    def pct(val, max_val): return min(100, (float(val or 0) / max(max_val, 1)) * 100)

    # Infrastructure Index (jalan, pelabuhan, bandara)
    road_pct = float(region.get("road_paved_pct", 0) or 0)
    ports = int(region.get("ports_count", 0) or 0)
    airports = int(region.get("airports_count", 0) or 0)
    infra = (road_pct * 0.6 + pct(ports, 5) * 0.25 + pct(airports, 2) * 0.15)

    # Connectivity Index (listrik, internet)
    electric_pct = float(region.get("electric_coverage_pct", 0) or 0)
    internet_pct = float(region.get("internet_coverage_pct", 0) or 0)
    connectivity = electric_pct * 0.6 + internet_pct * 0.4

    # Human Development (sekolah, faskes per penduduk)
    pop = max(int(region.get("population", 1) or 1), 1)
    schools = int(region.get("schools_count", 0) or 0)
    health = int(region.get("health_facilities_count", 0) or 0)
    hdi = min(100, (pct(schools / pop * 10000, 20) + pct(health / pop * 10000, 10)) / 2)

    # Economic Potential (UMKM, produksi komoditas)
    umkm = int(region.get("umkm_count", 0) or 0)
    commodity_cap = float(region.get("commodity_production_capacity", 0) or 0)
    economic = min(100, pct(umkm, 1000) * 0.5 + pct(commodity_cap, 5000) * 0.5)

    # Development Priority Score (invers: makin rendah skor = makin prioritas)
    avg = (infra + connectivity + hdi + economic) / 4
    priority = 100 - avg  # tinggi = butuh pembangunan

    return {
        "infrastructure_index": round(infra, 1),
        "connectivity_index": round(connectivity, 1),
        "human_development_index": round(hdi, 1),
        "economic_potential_score": round(economic, 1),
        "development_priority_score": round(priority, 1),
        "overall_readiness": round(avg, 1),
        "color": "success" if avg >= 65 else "warning" if avg >= 40 else "danger",
        "status": "Siap Investasi" if avg >= 65 else "Berkembang" if avg >= 40 else "Prioritas Pembangunan",
    }


# ─── INFLATION SCORING ─────────────────────────────────────────────────────

def score_commodity_inflation(commodity: dict) -> dict:
    """Hitung indeks inflasi dan prediksi dari data komoditas manual."""
    price_prev = float(commodity.get("price_last_month", 0) or 0)
    price_now = float(commodity.get("price_current", 0) or 0)
    stock = float(commodity.get("stock_available", 0) or 0)
    production = float(commodity.get("production_volume", 0) or 0)

    if price_prev <= 0:
        return {"error": "Harga bulan lalu harus diisi"}

    change_pct = ((price_now - price_prev) / price_prev) * 100
    annualized = change_pct * 12

    # Risk assessment
    if change_pct > 15:
        risk = "Tinggi"; risk_color = "danger"
    elif change_pct > 5:
        risk = "Sedang"; risk_color = "warning"
    else:
        risk = "Rendah"; risk_color = "success"

    # Prediksi bulan depan (simple momentum + reversion)
    reversion_factor = -0.3 if abs(change_pct) > 10 else 0.0
    predicted_change = change_pct * (0.7 + reversion_factor)
    predicted_price = round(price_now * (1 + predicted_change / 100), 0)

    # Supply demand pressure
    supply_pressure = "Ketat" if stock < production * 0.3 else "Normal" if stock < production else "Longgar"

    return {
        "price_change_pct": round(change_pct, 2),
        "annualized_inflation_pct": round(annualized, 2),
        "risk_level": risk,
        "risk_color": risk_color,
        "predicted_price_next_month": predicted_price,
        "predicted_change_pct": round(predicted_change, 2),
        "supply_pressure": supply_pressure,
        "intervention_urgency": "Segera" if change_pct > 15 else "Pantau" if change_pct > 5 else "Normal",
    }


# ─── COMMUNITY / ADAT SCORING ──────────────────────────────────────────────

def score_community_equity(adat: dict) -> dict:
    """Hitung Community Equity Index dari data adat manual."""
    support_pct = float(adat.get("community_support_pct", 50) or 50)
    equity_pct = float(adat.get("community_equity_pct", 0) or 0)
    conflict_potential = adat.get("conflict_potential", "rendah")
    consent_status = adat.get("consent_status", "proses konsultasi")

    # Community Equity Index
    equity_idx = equity_pct  # % kepemilikan langsung

    # Social Acceptance Score
    consent_bonus = {"disetujui": 30, "proses konsultasi": 10, "belum disetujui": 0}.get(consent_status, 10)
    social_acceptance = min(100, support_pct * 0.7 + consent_bonus)

    # Conflict Risk
    conflict_map = {"rendah": 20, "sedang": 55, "tinggi": 85}
    conflict_risk = conflict_map.get(conflict_potential.lower(), 50)

    # Benefit Distribution Score
    kk = int(adat.get("household_count", 0) or 0)
    benefit_score = min(100, equity_pct * 1.5 + (support_pct * 0.2))

    # Sustainability Score
    sustainability = min(100, (social_acceptance * 0.4 + equity_idx * 0.3 + (100 - conflict_risk) * 0.3))

    return {
        "community_equity_index": round(equity_idx, 1),
        "social_acceptance_score": round(social_acceptance, 1),
        "conflict_risk_score": round(conflict_risk, 1),
        "conflict_risk_level": conflict_potential.capitalize(),
        "conflict_risk_color": "danger" if conflict_risk >= 65 else "warning" if conflict_risk >= 40 else "success",
        "benefit_distribution_score": round(benefit_score, 1),
        "sustainability_score": round(sustainability, 1),
        "recommendation": (
            "Layak Dilanjutkan" if sustainability >= 65 and conflict_risk < 55 else
            "Perlu Konsultasi Tambahan" if sustainability >= 45 else
            "Risiko Konflik — Perlu Mediasi"
        ),
        "rec_color": (
            "success" if sustainability >= 65 and conflict_risk < 55 else
            "warning" if sustainability >= 45 else "danger"
        ),
    }


# ─── EXECUTIVE / INTEGRATED IRI ────────────────────────────────────────────

def compute_integrated_iri(all_data: dict) -> dict:
    """
    Papua Integrated Readiness Index dari seluruh modul.
    all_data: {projects, regions, commodities, forum_activities, adat_records}
    """
    projects = all_data.get("projects", [])
    regions = all_data.get("regions", [])
    commodities = all_data.get("commodities", [])
    adat_records = all_data.get("adat_records", [])

    # Investment Readiness Score (avg dari proyek)
    if projects:
        proj_scores = [score_investment_readiness(p)["overall"] for p in projects]
        inv_readiness = sum(proj_scores) / len(proj_scores)
    else:
        inv_readiness = 0.0

    # Regional Economic Score (avg dari wilayah)
    if regions:
        reg_scores = [score_region(r)["overall_readiness"] for r in regions]
        reg_economic = sum(reg_scores) / len(reg_scores)
    else:
        reg_economic = 0.0

    # Inflation Stability Score (invers dari avg price change)
    if commodities:
        changes = []
        for c in commodities:
            s = score_commodity_inflation(c)
            if "price_change_pct" in s:
                changes.append(abs(s["price_change_pct"]))
        avg_change = sum(changes) / len(changes) if changes else 0
        inflation_stability = max(0, 100 - avg_change * 3)
    else:
        inflation_stability = 50.0

    # Community Acceptance Score
    if adat_records:
        adat_scores = [score_community_equity(a)["social_acceptance_score"] for a in adat_records]
        community_acceptance = sum(adat_scores) / len(adat_scores)
    else:
        community_acceptance = 0.0

    # Infrastructure Score (from regions)
    if regions:
        infra_scores = [score_region(r)["infrastructure_index"] for r in regions]
        infra_score = sum(infra_scores) / len(infra_scores)
    else:
        infra_score = 0.0

    # Data Trust Score (berdasarkan kelengkapan data yang diinput)
    data_completeness = sum([
        min(100, len(projects) * 10),
        min(100, len(regions) * 14),
        min(100, len(commodities) * 20),
        min(100, len(adat_records) * 20),
    ]) / 4

    # Integrated IRI
    iri = (
        inv_readiness * 0.30 +
        reg_economic * 0.20 +
        inflation_stability * 0.15 +
        community_acceptance * 0.20 +
        infra_score * 0.15
    )

    return {
        "iri": round(iri, 1),
        "investment_readiness_score": round(inv_readiness, 1),
        "regional_economic_score": round(reg_economic, 1),
        "inflation_stability_score": round(inflation_stability, 1),
        "community_acceptance_score": round(community_acceptance, 1),
        "infrastructure_score": round(infra_score, 1),
        "data_trust_score": round(data_completeness, 1),
        "iri_assessment": "Sangat Baik" if iri >= 75 else "Baik" if iri >= 55 else "Perlu Perhatian" if iri >= 35 else "Kritis",
        "iri_color": "success" if iri >= 75 else "primary" if iri >= 55 else "warning" if iri >= 35 else "danger",
        "total_projects": len(projects),
        "total_regions": len(regions),
        "total_commodities": len(commodities),
    }
