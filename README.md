# ENVICOTE — Environment in Context

> **Understand Earth. Explore Beyond.**

ENVICOTE is an AI-powered educational scientific data exploration platform built primarily for **Indian Class 11 and Class 12 science students**. It turns publicly accessible scientific datasets from **NASA**, **NOAA**, **Copernicus (CAMS)**, **WDC-SILSO**, and **NSIDC** into two complementary experiences:

1. **Data Explorer** — A structured scientific dashboard with 8 dedicated category pages, interactive Plotly visualizations, dataset/city/time filtering, CSV/JSON exports, and NCERT Class 11–12 7-part learning guides.
2. **EXPLORA** — An evidence-grounded scientific investigation engine (not just a chatbot) that maps student questions to real verified datasets, runs Pandas & NumPy statistics, generates interactive charts, separates **Observed Facts / Possible Interpretations / Hypotheses / Cannot Be Established**, and refuses to fabricate data for out-of-scope questions.

---

## Project Structure

```text
ENVICOTE/
├── datasets/
│   ├── acquire_datasets.py     # Reproducible download & SHA-256 verification script
│   ├── manifest.json           # Full provenance registry (18 real datasets)
│   ├── raw/                    # Unmodified downloaded source files
│   └── processed/              # Validated normalized CSV time series
├── backend/
│   ├── requirements.txt
│   └── app/
│       ├── main.py             # FastAPI REST API endpoints
│       ├── config.py           # Environment & optional backend AI config
│       ├── models.py           # Pydantic v2 schemas
│       ├── data_store.py       # Dataset loader, cache & live refresh
│       ├── analytics.py        # Pandas / NumPy statistical engine
│       ├── education.py        # Class 12 NCERT-aligned 7-part guides & glossary
│       ├── explora_engine.py   # 10-step scientific investigation engine
│       └── ai_provider.py      # Backend-only Gemini/OpenAI + deterministic fallback
├── frontend/
│   ├── package.json
│   └── src/
│       ├── api/client.ts       # Typed REST client
│       ├── components/         # Navbar, SearchBar, PlotlyChart, EducationPanel, ProvenanceCard
│       └── pages/              # Home, Explorer, Category, EXPLORA, DataSources, About
├── docs/
│   ├── ARCHITECTURE.md
│   └── SCIENTIFIC_METHODOLOGY.md
├── .env.example
├── start-envicote.ps1          # One-command Windows launcher
└── README.md
```

---

## Verified Scientific Datasets (18 Datasets)

| Category | Dataset(s) | Institution | Units | Coverage | Mode |
| --- | --- | --- | --- | --- | --- |
| **Temperature** | Global Land+Ocean (Annual & Monthly), Land-only, Ocean-only | NOAA NCEI (NOAAGlobalTemp) | `°C anomaly` | 1850–2025 | Historical Verified |
| **Air Quality (AQI)** | Daily US AQI + PM2.5, PM10, NO₂, O₃ (5 Indian cities) | Copernicus CAMS (via Open-Meteo) | `US AQI (index)` / `µg/m³` | 60-day rolling snapshot | Cached Reanalysis (Refreshable) |
| **Atmospheric CO₂** | Mauna Loa Monthly (Keeling Curve), Annual & Global Marine | NOAA GML | `ppm` | 1958–2026 | Historical Verified |
| **Rainfall** | Annual & Monthly Precipitation (7 Indian climate zones) | NASA LaRC POWER (MERRA-2) | `mm/year` / `mm/month` | 2001–2025 | Cached Reanalysis |
| **Humidity** | Relative Humidity (RH2M) & Specific Humidity (QV2M) | NASA LaRC POWER (MERRA-2) | `% (RH)` / `g/kg` | 2001–2025 | Cached Reanalysis |
| **Sea Level** | Global Mean Sea Level (TOPEX/Jason/Sentinel-6) | NOAA LSA | `mm` | 1993–present | Historical Verified |
| **Solar Activity** | International Sunspot Number v2.0 (Yearly & Monthly) | WDC-SILSO, Royal Observatory of Belgium | `sunspot index` | 1700–present | Historical Verified |
| **Other Data** | Global Methane (CH₄), Nitrous Oxide (N₂O), Arctic Sea Ice (Sep min), Ocean Heat Content (0–2000 m) | NOAA GML, NSIDC, NOAA NCEI | `ppb`, `million km²`, `10²² J` | 1957–present | Historical Verified |

Every dataset entry in `datasets/manifest.json` preserves its original repository URL, documentation link, institution, measurement units, time/geographic coverage, UTC retrieval timestamp, SHA-256 checksum, and documented limitations.

---

## Installation & Setup

### Prerequisites
- **Python 3.11+** (tested on Python 3.12.10)
- **Node.js 18+ LTS** & npm

### 1. Re-acquire / verify datasets (optional — already included)
```powershell
python datasets\acquire_datasets.py
```

### 2. Backend setup (FastAPI + Pandas + NumPy)
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt
```

### 3. Frontend setup (React + TypeScript + Tailwind + Plotly)
```powershell
cd ..\frontend
npm install
```
*(If Windows PowerShell blocks `npm.ps1`, run `npm.cmd install`.)*

### 4. Optional Backend AI Configuration
By default, **EXPLORA** uses a clearly labelled **Deterministic Statistical Explainer** grounded strictly in computed dataset values — no API key is required.

To enable optional Gemini or OpenAI phrasing strictly on the backend:
1. Copy `.env.example` to `.env` in the project root.
2. Set `ENVICOTE_AI_PROVIDER=gemini` (or `openai`) and provide your key.
3. Restart the backend. Keys are **never** exposed to the frontend.

---

## Running ENVICOTE

### Option A: One-command launcher (Windows PowerShell)
```powershell
.\start-envicote.ps1
```

### Option B: Run manually in two terminals

**Terminal 1 — FastAPI Backend (`http://127.0.0.1:8000`)**
```powershell
cd backend
.\.venv\Scripts\uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

**Terminal 2 — Vite React Frontend (`http://localhost:5173`)**
```powershell
cd frontend
npm.cmd run dev
```

Open **http://localhost:5173** in your browser. Interactive API docs are available at **http://127.0.0.1:8000/docs**.

---

## Technology Stack

- **Frontend:** React 18, TypeScript, Vite, Tailwind CSS, Plotly.js (`plotly.js-dist-min`), React Router, Lucide Icons
- **Backend:** Python 3.12, FastAPI, Uvicorn, Pydantic v2, HTTPX
- **Scientific Analytics:** Pandas, NumPy (linear regression, Pearson `r`/`R²`, cycle peak detection, inter-annual variability, seasonal climatology)
- **Data Formats:** CSV and JSON (original raw archives + normalized download endpoints)

---

## Known Limitations

- **NASA POWER** rainfall/humidity and **Copernicus CAMS** air-quality records are gridded atmospheric reanalysis/analysis products (~40–50 km cells), not single rooftop ground gauges.
- **AQI Units & Scale:** US AQI is a dimensionless health-risk index (0–500) rather than a direct concentration; breakpoints differ slightly from India's CPCB National AQI scale. PM2.5/PM10 are displayed separately in `µg/m³`.
- **Correlation vs Causation:** EXPLORA highlights Pearson `r` and `R²` for cross-dataset questions, while reminding students that statistical correlation alone requires physical mechanisms and control of confounders.
- **Scope Guard:** Questions outside the 18 verified datasets (e.g., stock prices, Mars weather, biodiversity counts) return an honest missing-data notice rather than fabricated answers.
