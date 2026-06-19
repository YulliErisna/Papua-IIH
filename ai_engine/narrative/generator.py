"""
ai_engine/narrative/generator.py

Menghasilkan narasi profesional otomatis dari data & skor.
Tidak bergantung API LLM eksternal — template-based yang cerdas.
"""
from __future__ import annotations
from datetime import datetime


def narrative_project(project: dict, scores: dict, env_risk: dict) -> str:
    name = project.get("name", "Proyek ini")
    sector = project.get("sector", "sektor terkait")
    regency = project.get("regency", "Papua Barat")
    inv = project.get("investment_value", 0)
    workers = project.get("workers_needed", 0)
    overall = scores.get("overall", 0)
    assessment = scores.get("assessment", "")
    adat = project.get("adat_status", "")
    land = project.get("land_status", "")
    risk_level = env_risk.get("risk_level", "Sedang")

    inv_str = f"Rp {inv/1_000_000_000:.1f} Miliar" if inv >= 1_000_000_000 else f"Rp {inv/1_000_000:.0f} Juta"

    adat_note = {
        "disetujui": "Konsultasi adat telah selesai dengan persetujuan penuh dari komunitas lokal, sehingga risiko sosial sangat rendah.",
        "proses konsultasi": "Proses konsultasi adat sedang berlangsung. Diperlukan percepatan agar proyek dapat segera memasuki tahap investasi.",
        "belum disetujui": "Persetujuan masyarakat adat belum diperoleh. Ini merupakan hambatan utama yang harus diselesaikan sebelum proyek dapat ditawarkan kepada investor.",
    }.get(adat, "Status persetujuan adat perlu dikonfirmasi.")

    land_note = {
        "tersedia": "Lahan sudah tersedia dan siap digunakan.",
        "proses": "Proses penyiapan lahan sedang berlangsung.",
        "belum tersedia": "Lahan belum tersedia dan memerlukan pengadaan segera.",
    }.get(land, "Status lahan perlu dikonfirmasi.")

    if overall >= 70:
        conclusion = (f"Berdasarkan analisis AI Papua-IIH, {name} dinyatakan LAYAK DITAWARKAN kepada investor "
                      f"dengan skor kesiapan {overall}/100. Proyek ini memiliki fundamental yang kuat dan "
                      f"risiko yang terkelola. Rekomendasi: segera siapkan paket informasi investasi dan "
                      f"presentasikan kepada calon investor yang relevan di sektor {sector}.")
    elif overall >= 45:
        conclusion = (f"Proyek {name} memiliki potensi yang baik namun masih memerlukan penguatan di beberapa aspek "
                      f"(skor: {overall}/100). Rekomendasi: selesaikan proses perizinan, percepat konsultasi adat, "
                      f"dan perkuat kesiapan infrastruktur sebelum ditawarkan kepada investor.")
    else:
        conclusion = (f"Proyek {name} saat ini berada pada kategori RISIKO TINGGI (skor: {overall}/100). "
                      f"Diperlukan intervensi signifikan terutama pada aspek lahan, perizinan, dan penerimaan sosial "
                      f"sebelum proyek ini layak dipresentasikan kepada investor.")

    return (
        f"{name} merupakan proyek investasi sektor {sector} yang berlokasi di {regency}, Papua Barat. "
        f"Proyek ini membutuhkan investasi sebesar {inv_str} dan berpotensi menyerap {workers:,} tenaga kerja lokal. "
        f"{adat_note} {land_note} Tingkat risiko lingkungan dinilai {risk_level}. {conclusion}"
    )


def narrative_region(region: dict, scores: dict) -> str:
    name = region.get("name", "Wilayah ini")
    overall = scores.get("overall_readiness", 0)
    infra = scores.get("infrastructure_index", 0)
    conn = scores.get("connectivity_index", 0)
    econ = scores.get("economic_potential_score", 0)
    status = scores.get("status", "")
    pop = region.get("population", 0)

    weak_areas = []
    if infra < 50: weak_areas.append("infrastruktur dasar")
    if conn < 50: weak_areas.append("konektivitas listrik dan internet")
    if econ < 50: weak_areas.append("pengembangan ekonomi lokal")

    priority_text = (
        f"Perlu prioritas pembangunan di: {', '.join(weak_areas)}." if weak_areas
        else "Kondisi wilayah sudah cukup baik di semua aspek."
    )

    if overall >= 65:
        outlook = f"berpotensi tinggi sebagai kawasan investasi prioritas"
    elif overall >= 40:
        outlook = f"dalam fase pengembangan dengan potensi signifikan jika infrastruktur diperkuat"
    else:
        outlook = f"memerlukan intervensi pembangunan yang intensif sebelum siap menerima investasi besar"

    return (
        f"{name} dengan populasi {pop:,} jiwa saat ini {outlook}. "
        f"Skor kesiapan keseluruhan {overall}/100 mencerminkan kondisi infrastruktur ({infra}/100), "
        f"konektivitas ({conn}/100), dan potensi ekonomi ({econ}/100). "
        f"{priority_text}"
    )


def narrative_commodity(commodity: dict, scores: dict) -> str:
    name = commodity.get("name", "Komoditas ini")
    change = scores.get("price_change_pct", 0)
    risk = scores.get("risk_level", "Sedang")
    predicted = scores.get("predicted_price_next_month", 0)
    supply = scores.get("supply_pressure", "Normal")
    urgency = scores.get("intervention_urgency", "Pantau")

    direction = "meningkat" if change > 0 else "menurun"

    if urgency == "Segera":
        rec = (f"Diperlukan intervensi SEGERA. Pemerintah daerah disarankan: "
               f"(1) operasi pasar murah, (2) percepatan distribusi dari daerah produsen, "
               f"(3) koordinasi dengan Bulog/Dinas Perdagangan untuk stabilisasi harga.")
    elif urgency == "Pantau":
        rec = (f"Kondisi perlu dipantau secara berkala. Antisipasi kenaikan lebih lanjut dengan "
               f"memastikan pasokan dari daerah produksi tetap lancar dan distribusi berjalan normal.")
    else:
        rec = "Kondisi harga stabil. Pertahankan pola distribusi dan produksi yang ada."

    return (
        f"Harga {name} {direction} sebesar {abs(change):.1f}% dibanding bulan lalu, "
        f"dengan tingkat risiko {risk}. Tekanan pasokan saat ini {supply}. "
        f"AI memprediksi harga bulan depan di kisaran Rp {predicted:,.0f}. {rec}"
    )


def narrative_adat(adat: dict, scores: dict) -> str:
    name = adat.get("territory_name", "Wilayah adat ini")
    community = adat.get("community_name", "komunitas")
    sustainability = scores.get("sustainability_score", 0)
    conflict_risk = scores.get("conflict_risk_level", "Sedang")
    rec = scores.get("recommendation", "")
    equity = scores.get("community_equity_index", 0)

    return (
        f"{name} yang dihuni oleh {community} memiliki Sustainability Score {sustainability}/100. "
        f"Tingkat potensi konflik dinilai {conflict_risk}. Porsi kepemilikan ekonomi masyarakat "
        f"saat ini {equity}% dari total proyek. "
        f"Berdasarkan analisis AI: {rec}. "
        f"{'Distribusi manfaat ekonomi sudah cukup merata.' if equity >= 30 else 'Perlu peningkatan porsi manfaat bagi komunitas lokal untuk menjamin keberlanjutan sosial proyek.'}"
    )


def narrative_executive_summary(iri_data: dict, timestamp: str = "") -> str:
    iri = iri_data.get("iri", 0)
    inv = iri_data.get("investment_readiness_score", 0)
    econ = iri_data.get("regional_economic_score", 0)
    infla = iri_data.get("inflation_stability_score", 0)
    comm = iri_data.get("community_acceptance_score", 0)
    infra = iri_data.get("infrastructure_score", 0)
    n_proj = iri_data.get("total_projects", 0)
    n_reg = iri_data.get("total_regions", 0)
    assessment = iri_data.get("iri_assessment", "")

    weakest = min([
        ("kesiapan investasi", inv), ("ekonomi regional", econ),
        ("stabilitas inflasi", infla), ("penerimaan komunitas", comm), ("infrastruktur", infra)
    ], key=lambda x: x[1])

    strongest = max([
        ("kesiapan investasi", inv), ("ekonomi regional", econ),
        ("stabilitas inflasi", infla), ("penerimaan komunitas", comm), ("infrastruktur", infra)
    ], key=lambda x: x[1])

    ts = timestamp or datetime.now().strftime("%d %B %Y")

    return (
        f"EXECUTIVE SUMMARY — PAPUA-IIH INTELLIGENCE PLATFORM\n"
        f"Tanggal Analisis: {ts}\n\n"
        f"Papua Integrated Readiness Index (IRI) Papua Barat saat ini berada di angka {iri}/100, "
        f"dengan kategori: {assessment}. Analisis ini didasarkan pada {n_proj} proyek investasi "
        f"dan {n_reg} data wilayah yang telah diinput ke dalam sistem.\n\n"
        f"Aspek terkuat: {strongest[0].title()} ({strongest[1]:.0f}/100). "
        f"Aspek yang memerlukan perhatian terbesar: {weakest[0].title()} ({weakest[1]:.0f}/100).\n\n"
        f"Rekomendasi Prioritas: {'Percepat penawaran proyek-proyek siap investasi kepada investor strategis.' if inv >= 60 else 'Perkuat kesiapan investasi dengan menyelesaikan perizinan dan konsultasi adat.'} "
        f"{'Jaga stabilitas harga komoditas melalui penguatan rantai pasokan.' if infla < 60 else 'Stabilitas harga komoditas dalam kondisi baik.'} "
        f"{'Tingkatkan pembangunan infrastruktur dasar sebagai prasyarat investasi.' if infra < 50 else 'Infrastruktur wilayah dalam kondisi mendukung.'}"
    )
