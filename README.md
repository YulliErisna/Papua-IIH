# Papua-IIH v4 — Hybrid Intelligence Platform
### Manual Data Input + AI Analysis Engine

Platform Government Intelligence Papua Barat yang **sepenuhnya aktif tanpa API eksternal**.
Semua data diinput secara manual, AI menghasilkan scoring, narasi, dan rekomendasi otomatis.

---

## ✨ Fitur Utama

| Modul | Fungsi |
|---|---|
| **AI Engine Dashboard** | Baca semua modul → analisis tren, ranking wilayah, project scorecard |
| **Marketplace Proyek (02)** | Form input proyek → AI hitung IRI, ROI potential, narasi investor |
| **Digital Twin (03)** | Input data wilayah → peta tematik warna (hijau/kuning/merah), ranking |
| **Monitoring Inflasi (04)** | Input harga komoditas → prediksi bulan depan, rekomendasi intervensi |
| **Forum FAH-PB (05)** | Input kegiatan → ringkasan rapat AI, daftar aksi, mapping stakeholder |
| **Hak Ulayat (06)** | Input data komunitas → Community Equity Index, conflict risk, mitigasi |
| **Executive Command (07)** | Agregasi semua modul → Papua IRI, executive summary AI untuk Gubernur |

---

## 🚀 Cara Menjalankan

### Opsi 1 — Frontend Saja (Paling Cepat)

```bash
# Buka langsung di browser:
Papua-IIH-v4/frontend/index.html

# Atau dengan local server:
cd Papua-IIH-v4/frontend
python3 -m http.server 3000
# Buka http://localhost:3000
```

> ⚠️ Tanpa backend, form input tidak akan tersimpan. Untuk fungsi penuh, jalankan backend.

### Opsi 2 — Backend + Frontend (Fungsi Penuh)

```bash
# Terminal 1 — Backend
cd Papua-IIH-v4
pip install fastapi uvicorn pydantic python-multipart
uvicorn backend.main:app --port 8000 --reload
# → http://localhost:8000/docs

# Terminal 2 — Frontend
cd Papua-IIH-v4/frontend
python3 -m http.server 3000
# → Buka http://localhost:3000
```

### Opsi 3 — Docker

```bash
docker compose up --build
# Frontend: http://localhost:3000
# Backend:  http://localhost:8000/docs
```

---

## 📋 Tidak Perlu API Key Apapun

Berbeda dengan versi sebelumnya, **Papua-IIH v4 tidak memerlukan**:
- ❌ BPS API Key
- ❌ BMKG API Key
- ❌ BKPM API Key
- ❌ Database PostgreSQL
- ❌ Redis
- ❌ LLM API Key (OpenAI, Claude, dll)

Semua analisis dilakukan oleh **AI engine internal** berbasis rumus scoring.
Data disimpan dalam file JSON lokal di `/tmp/papua_iih_data/`.

---

## 🎨 Desain

- **Latar belakang**: Putih (#ffffff, #f4f6fb)
- **Warna primer**: Biru tua (#0d47a1) — Bootstrap `primary`
- **Aksen emas**: (#b8860b) untuk indikator penting
- **Ikon**: Bootstrap Icons 1.11
- **Font**: Inter + Plus Jakarta Sans
- **UI Framework**: Bootstrap 5.3

---

## 🧠 AI Scoring Engine

Semua skor dihitung dari rumus berikut:

### Investment Readiness Score (IRS)
```
IRS = land_score×25% + adat_score×25% + infra_score×20% + economic_score×15% + completeness×15%
```

### Region Readiness Index
```
Region = infrastructure×30% + connectivity×25% + human_development×20% + economic×25%
```

### Inflation Risk Score
```
change_pct = (price_current - price_last_month) / price_last_month × 100
Risk: Tinggi if change > 15%, Sedang if > 5%, Rendah otherwise
```

### Community Equity Index
```
social_acceptance = support_pct×70% + consent_bonus
conflict_risk = berdasarkan conflict_potential (rendah/sedang/tinggi)
sustainability = social_acceptance×40% + equity_pct×30% + (100-conflict_risk)×30%
```

### Papua Integrated IRI
```
IRI = investment_readiness×30% + regional_economic×20% + inflation_stability×15%
    + community_acceptance×20% + infrastructure×15%
```
