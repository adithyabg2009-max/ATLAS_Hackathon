# ENVICOTE Architecture

**ENVICOTE** (*Environment in Context*) is a full-stack scientific data exploration platform designed for Class 11 and Class 12 science students.

## System Overview

```text
+-------------------------------------------------------------------+
|               React + TypeScript + Tailwind Frontend              |
|  - Homepage, Search, 8 Data Explorer Pages, EXPLORA Workbench     |
|  - Plotly Interactive Charts (Line / Bar / Scatter / Dual)        |
|  - 7-Part Class 12 Scientific Guides + Glossary + Provenance      |
+---------------------------------+---------------------------------+
                                  | HTTP/JSON (Vite proxy -> /api)
                                  v
+-------------------------------------------------------------------+
|                   Python + FastAPI Backend                        |
|  - /api/health                 Backend & AI provider status       |
|  - /api/categories             8 categories & real dataset counts |
|  - /api/datasets               Full verified provenance registry  |
|  - /api/datasets/{id}          Filtered series + stats + guide    |
|  - /api/datasets/{id}/download Raw/processed CSV or JSON export   |
|  - /api/datasets/{id}/refresh  Explicit live refresh (where live) |
|  - /api/search                 Unified topic/dataset/Q search     |
|  - /api/explora/investigate    10-step investigation pipeline     |
|  - /api/explora/suggestions    Guided investigation prompts       |
+---------------------------------+---------------------------------+
                                  |
          +-----------------------+-----------------------+
          v                                               v
+-------------------------------+       +---------------------------+
|     Pandas / NumPy Engine     |       |   Optional AI Provider    |
|  - Data loading & validation  |       |  - Gemini / OpenAI (env)  |
|  - Linear regression & trends |       |  - Strict grounding JSON  |
|  - Pearson r & R^2 alignment  |       |  - Never leaks API keys   |
|  - Peak/cycle detection       |       |  - Deterministic fallback |
|  - Inter-annual variability   |       |    when key is absent     |
+---------------+---------------+       +---------------------------+
                |
                v
+-------------------------------------------------------------------+
|          datasets/ (Real Verified Scientific Repositories)        |
|  raw/            Unmodified downloads (NOAA, NASA, SILSO, etc.)   |
|  processed/      Normalized CSV & JSON time-series tables         |
|  manifest.json   Source URL, institution, units, coverage,        |
|                  retrieval date, data mode, limitations, SHA-256  |
+-------------------------------------------------------------------+
```

## Data Integrity Contract

Every dataset served by ENVICOTE must have an entry in `datasets/manifest.json` containing:

1. `id` & `title`
2. `category` (one of the 8 scientific categories)
3. `institution` & `source_name`
4. `source_url` (direct repository endpoint)
5. `reference_url` (human-readable documentation page)
6. `units` & `unit_explanation`
7. `time_coverage` & `geographic_coverage`
8. `temporal_resolution` (e.g., annual, monthly, hourly)
9. `data_mode` (`historical_verified`, `cached_reanalysis`, or `live_refreshed`)
10. `retrieved_at` (ISO-8601 UTC timestamp)
11. `sha256` (checksum of the raw file)
12. `row_count` & `limitations`

## EXPLORA 10-Step Investigation Pipeline

1. **Question Reception** — Captures the student's natural-language question and optional conversation context.
2. **Topic Identification** — Classifies the question into one or more scientific domains (temperature, CO₂, rainfall, humidity, sea level, solar activity, AQI, methane, sea ice, or out-of-scope).
3. **Variable & Metric Mapping** — Identifies required physical variables, units, and statistical methods (trend, comparison, variability, cycle detection, correlation).
4. **Dataset Retrieval** — Matches verified dataset(s) from `manifest.json`; honestly reports gaps if none exist.
5. **Data Processing & Validation** — Loads time-series via Pandas, drops flagged missing sentinel values, aligns timestamps for cross-dataset analysis, verifies minimum sample size.
6. **Visualization Generation** — Produces Plotly-ready chart specifications with explicit axis titles, units, baselines, and trendlines.
7. **Evidence-Grounded Explanation** — Passes *only* verified computed statistics and metadata to the explanation layer (optional backend LLM or labelled deterministic engine). Separates:
   - Observed Facts
   - Possible Interpretations
   - Hypotheses
   - Conclusions That Cannot Be Established From Available Data
8. **Source Attribution** — Embeds original publishing institution, direct URL, retrieval date, and data limitations.
9. **Follow-Up Threading** — Allows follow-up questions that carry forward the active investigation's dataset context.
10. **Next Investigations** — Suggests concrete related questions for deeper inquiry.
