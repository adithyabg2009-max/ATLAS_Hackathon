"""EXPLORA — Evidence-Grounded Scientific Investigation Engine for ENVICOTE.

Implements the complete 10-step investigation pipeline:
  1. Receive question & optional follow-up context
  2. Identify scientific topic (or honestly flag unsupported/out-of-scope)
  3. Identify required physical variables & statistical methods
  4. Retrieve relevant verified dataset(s) from DataStore
  5. Process & validate real rows with Pandas / NumPy
  6. Build Plotly-ready interactive chart specifications
  7. Generate student-friendly Class 12 explanation separating Observed Facts,
     Possible Interpretations, Hypotheses, and Cannot Be Established
  8. Attach verified source attribution & limitations
  9. Support follow-up threading
 10. Suggest next scientific investigations
"""
from __future__ import annotations

import re
import uuid
from typing import Any, Optional

import numpy as np
import pandas as pd

from .ai_provider import synthesize_grounded_explanation
from .analytics import (
    compute_correlation,
    compute_period_comparison,
    compute_series_stats,
    compute_variability_metrics,
    detect_solar_cycles,
)
from .data_store import store

SUGGESTED_INVESTIGATIONS: list[dict[str, str]] = [
    {
        "title": "Is Earth's temperature increasing?",
        "category": "Temperature",
        "description": "Analyze 176 years of NOAA global surface temperature anomalies and warming rate per decade.",
    },
    {
        "title": "How has atmospheric CO2 changed?",
        "category": "Atmospheric CO₂",
        "description": "Explore the Mauna Loa Keeling Curve, seasonal photosynthesis swings, and ppm growth rate.",
    },
    {
        "title": "Is there a relationship between temperature and CO2?",
        "category": "Cross-Dataset",
        "description": "Align NOAA temperature and CO₂ by year, run Pearson correlation & regression, and discuss causation.",
    },
    {
        "title": "Can solar activity explain recent global warming?",
        "category": "Cross-Dataset",
        "description": "Test solar sunspot cycles against global temperature since 1950 to evaluate the solar hypothesis.",
    },
    {
        "title": "Does rainfall vary between different years?",
        "category": "Rainfall",
        "description": "Measure inter-annual monsoon variability across Mumbai, Chennai, Cherrapunji, Jaipur, or Leh.",
    },
    {
        "title": "How does solar activity change over time?",
        "category": "Solar Activity",
        "description": "Detect ~11-year Schwabe solar cycle peaks across 326 years of SILSO sunspot observations.",
    },
    {
        "title": "How is sea level changing?",
        "category": "Sea Level",
        "description": "Track satellite radar altimetry rise in mm/year and compare early vs recent rates.",
    },
    {
        "title": "What is happening to air quality in Delhi vs Bengaluru?",
        "category": "AQI",
        "description": "Compare US AQI (dimensionless index) and PM2.5 (µg/m³) between inland and plateau cities.",
    },
    {
        "title": "How does humidity differ between coastal and inland cities?",
        "category": "Humidity",
        "description": "Contrast Relative Humidity (%) vs Specific Humidity (g/kg) for Mumbai, New Delhi, and Leh.",
    },
    {
        "title": "How is Arctic sea ice changing?",
        "category": "Other Data",
        "description": "Investigate 48 years of NSIDC September sea-ice minimums and ice-albedo feedback.",
    },
]

CITY_ALIASES: dict[str, str] = {
    "delhi": "delhi",
    "new delhi": "delhi",
    "mumbai": "mumbai",
    "bombay": "mumbai",
    "bengaluru": "bengaluru",
    "bangalore": "bengaluru",
    "chennai": "chennai",
    "madras": "chennai",
    "kolkata": "kolkata",
    "calcutta": "kolkata",
    "cherrapunji": "cherrapunji",
    "sohra": "cherrapunji",
    "meghalaya": "cherrapunji",
    "jaipur": "jaipur",
    "rajasthan": "jaipur",
    "leh": "leh",
    "ladakh": "leh",
}

CITY_LABELS: dict[str, str] = {
    "delhi": "New Delhi",
    "mumbai": "Mumbai",
    "bengaluru": "Bengaluru",
    "chennai": "Chennai",
    "kolkata": "Kolkata",
    "cherrapunji": "Sohra / Cherrapunji",
    "jaipur": "Jaipur",
    "leh": "Leh",
}


def _extract_cities(q_lower: str) -> list[str]:
    hits: list[tuple[int, str]] = []
    seen: set[str] = set()
    # Match longer phrases first so "new delhi" wins over "delhi", then sort by position in question
    for alias in sorted(CITY_ALIASES.keys(), key=len, reverse=True):
        m = re.search(rf"\b{re.escape(alias)}\b", q_lower)
        if m:
            canonical = CITY_ALIASES[alias]
            if canonical not in seen:
                seen.add(canonical)
                hits.append((m.start(), canonical))
    hits.sort(key=lambda item: item[0])
    return [city for _, city in hits]


def _extract_start_year(q_lower: str) -> Optional[int]:
    m_since = re.search(r"\b(?:since|from|after)\s+(1[7-9]\d{2}|20[0-2]\d)\b", q_lower)
    if m_since:
        return int(m_since.group(1))
    m_last = re.search(r"\blast\s+(\d{1,3})\s+years?\b", q_lower)
    if m_last:
        yrs = int(m_last.group(1))
        if 5 <= yrs <= 200:
            return max(1700, 2025 - yrs + 1)
    return None


def _identify_topic(question: str, previous_topic: Optional[str]) -> str:
    q = question.lower().strip()

    has_temp = any(k in q for k in ("temperature", "warming", "warm", "hot", "heat", "global warming", "climate change", "celsius", "hottest"))
    has_co2 = any(k in q for k in ("co2", "co₂", "carbon dioxide", "keeling", "carbon", "ppm"))
    has_solar = any(k in q for k in ("solar", "sunspot", "sun spot", "sun", "schwabe", "irradiance"))
    has_rain = any(k in q for k in ("rain", "rainfall", "precipitation", "monsoon", "drought", "wet", "dry"))
    has_hum = any(k in q for k in ("humidity", "moisture", "vapour", "vapor", "dew point", "humid"))
    has_sea = any(k in q for k in ("sea level", "ocean level", "tide", "coastal rise", "altimetry", "rising sea"))
    has_aqi = any(k in q for k in ("aqi", "air quality", "pm2.5", "pm25", "pm10", "pollution", "smog", "pollutant", "air pollution"))
    has_ice = any(k in q for k in ("sea ice", "arctic", "ice extent", "glacier melt", "polar ice", "albedo"))
    has_ohc = any(k in q for k in ("ocean heat", "zettajoule", "stored heat", "deep ocean", "ocean warming"))
    has_ch4 = any(k in q for k in ("methane", "ch4", "ch₄", "nitrous", "n2o", "n₂o", "greenhouse gas"))
    has_relation = any(k in q for k in ("relationship", "correlation", "correlate", "cause", "explain", "link", "compare", "affect", "connected", "vs", "versus", "between"))

    # Clearly out-of-scope keywords — check FIRST so e.g. "temperature on Mars"
    # is honestly refused instead of misrouted to Earth's global temperature.
    out_of_scope = any(k in q for k in (
        "stock", "crypto", "bitcoin", "cricket", "football", "tiger", "elephant",
        "mars", "jupiter", "venus", "saturn", "pluto", "mercury", "neptune", "exoplanet",
        "moon surface", "lunar", "gdp", "election", "movie",
        "earthquake", "tsunami", "volcano", "hurricane", "tomorrow's weather",
        "weather tomorrow", "forecast next week", "ozone hole", "soil ph", "biodiversity",
        "population of", "deficiency", "vitamin", "covid", "disease", "my city tomorrow",
    ))
    if out_of_scope:
        return "unsupported"

    # Specific cross-dataset topics first
    if has_temp and has_co2:
        return "temp_co2_correlation"
    if (has_solar and has_temp) or (has_solar and any(k in q for k in ("warming", "climate", "explain recent"))):
        return "temp_vs_solar"
    if has_ohc:
        return "ocean_heat_content"
    if has_ice:
        return "arctic_sea_ice"
    if has_ch4 and not has_temp:
        return "methane_and_ghg"
    if has_aqi:
        return "aqi_analysis"
    if has_sea:
        return "sea_level_trend"
    if has_hum:
        return "humidity_comparison"
    if has_rain:
        return "rainfall_variability"
    if has_solar:
        return "solar_cycles"
    if has_co2:
        return "co2_trend"
    if has_temp:
        return "temperature_trend"

    # Follow-up inheritance if user says "what about since 1980?" or "why?" or "what about Mumbai?"
    is_followup = any(k in q for k in (
        "what about", "how about", "and ", "why", "explain more", "tell me more",
        "last ", "since ", "recent", "compare", "city", "chennai", "mumbai",
        "delhi", "bengaluru", "jaipur", "leh", "cherrapunji", "kolkata", "land", "ocean",
    ))
    if previous_topic and previous_topic != "unsupported" and is_followup:
        return previous_topic

    if has_relation and not previous_topic:
        return "unsupported"

    return "unsupported"


def _apply_ai_override(
    base_result: dict[str, Any],
    context_payload: dict[str, Any],
) -> dict[str, Any]:
    override, engine_id, engine_label, is_det = synthesize_grounded_explanation(context_payload)
    base_result["explanation_engine"] = engine_id
    base_result["explanation_engine_label"] = engine_label
    base_result["is_deterministic_fallback"] = is_det

    if override:
        base_result["summary_answer"] = str(override["summary_answer"])
        base_result["student_explanation"] = str(override["student_explanation"])
        base_result["evidence"] = {
            "observed_facts": [str(x) for x in override["observed_facts"][:6]],
            "possible_interpretations": [str(x) for x in override["possible_interpretations"][:5]],
            "hypotheses": [str(x) for x in override["hypotheses"][:4]],
            "cannot_be_established": [str(x) for x in override["cannot_be_established"][:5]],
        }
    return base_result


def _pipeline_steps(topic_label: str, variables: list[str], ds_titles: list[str], row_total: int, chart_title: str, engine_label: str, supported: bool = True) -> list[dict[str, Any]]:
    if not supported:
        return [
            {"step": 1, "title": "Receive Student Question", "status": "complete", "summary": "Parsed question text and checked conversation context."},
            {"step": 2, "title": "Identify Scientific Topic", "status": "limited", "summary": f"Classified as outside current verified catalog ({topic_label})."},
            {"step": 3, "title": "Identify Variables & Metrics", "status": "skipped", "summary": "No verified variable mapping available in ENVICOTE's dataset registry."},
            {"step": 4, "title": "Find Verified Dataset", "status": "limited", "summary": "0 matching verified datasets found. ENVICOTE refuses to fabricate data."},
            {"step": 5, "title": "Validate & Process Data", "status": "skipped", "summary": "Skipped because no source observations exist."},
            {"step": 6, "title": "Generate Visualization", "status": "skipped", "summary": "No chart rendered to prevent misleading or invented visuals."},
            {"step": 7, "title": "Explain Limitations Honestly", "status": "complete", "summary": "Communicated missing data gap and offered verified alternative investigations."},
        ]
    return [
        {"step": 1, "title": "Receive Student Question", "status": "complete", "summary": "Captured natural-language inquiry and active follow-up context."},
        {"step": 2, "title": "Identify Scientific Topic", "status": "complete", "summary": f"Matched domain: {topic_label}."},
        {"step": 3, "title": "Identify Variables & Metrics", "status": "complete", "summary": ", ".join(variables)},
        {"step": 4, "title": "Find Verified Dataset", "status": "complete", "summary": f"Selected {len(ds_titles)} verified dataset(s): {'; '.join(ds_titles)}."},
        {"step": 5, "title": "Process & Validate Data", "status": "complete", "summary": f"Loaded {row_total:,} verified numeric observations via Pandas/NumPy; filtered sentinel missing values."},
        {"step": 6, "title": "Generate Visualization", "status": "complete", "summary": f"Built interactive Plotly chart specification: '{chart_title}'."},
        {"step": 7, "title": "Generate Grounded Explanation", "status": "complete", "summary": f"Synthesized evidence via {engine_label}."},
        {"step": 8, "title": "Attach Source Attribution", "status": "complete", "summary": "Linked publishing institution, original repository URL, retrieval timestamp, and data limitations."},
    ]


def run_investigation(
    question: str,
    follow_up_context: Optional[str] = None,
    previous_topic: Optional[str] = None,
    preferred_city: Optional[str] = None,
) -> dict[str, Any]:
    inv_id = f"inv-{uuid.uuid4().hex[:10]}"
    q_lower = question.lower()
    topic = _identify_topic(question, previous_topic)
    cities_found = _extract_cities(q_lower)
    if not cities_found and preferred_city:
        cities_found = [preferred_city.lower()]
    start_year = _extract_start_year(q_lower)

    # ------------------------------------------------------------------
    # UNSUPPORTED / OUT-OF-SCOPE
    # ------------------------------------------------------------------
    if topic == "unsupported":
        reason = (
            "ENVICOTE currently hosts 18 verified scientific datasets covering Global Temperature (NOAA), "
            "Atmospheric CO₂/CH₄/N₂O (NOAA GML), Rainfall & Humidity for 7 Indian climate zones (NASA POWER), "
            "Air Quality Index & PM2.5/PM10 for 5 Indian cities (Copernicus CAMS), Global Sea Level (NOAA LSA), "
            "Solar Sunspot Activity (WDC-SILSO), Arctic Sea Ice (NSIDC), and Ocean Heat Content (NOAA NCEI). "
            "No verified dataset in our local repository directly answers your question, so EXPLORA will not invent numbers or cite imaginary sources."
        )
        return {
            "investigation_id": inv_id,
            "question": question,
            "supported": False,
            "topic": "unsupported",
            "topic_label": "Outside Current Dataset Scope",
            "variables_required": [],
            "explanation_engine": "deterministic",
            "explanation_engine_label": "Deterministic Scope Guard (No Fabrication)",
            "is_deterministic_fallback": True,
            "summary_answer": "I cannot answer this question with verified evidence yet because ENVICOTE does not currently have a matching scientific dataset.",
            "student_explanation": reason,
            "evidence": {
                "observed_facts": [
                    "0 verified datasets in ENVICOTE's manifest matched this question's required variables.",
                ],
                "possible_interpretations": [],
                "hypotheses": [],
                "cannot_be_established": [
                    "Any quantitative answer, trend, or correlation for this topic without retrieving a reputable primary dataset first.",
                ],
            },
            "pipeline": _pipeline_steps("Outside Current Scope", [], [], 0, "", "", supported=False),
            "datasets_used": [],
            "key_stats": [],
            "chart": None,
            "secondary_chart": None,
            "missing_data_reason": reason,
            "follow_up_questions": [
                "Is Earth's temperature increasing?",
                "Is there a relationship between temperature and CO2?",
                "Does rainfall vary between different years?",
            ],
            "suggested_investigations": SUGGESTED_INVESTIGATIONS[:6],
            "glossary": [],
        }

    # ------------------------------------------------------------------
    # 1. TEMPERATURE TREND
    # ------------------------------------------------------------------
    if topic == "temperature_trend":
        is_land = "land" in q_lower and "ocean" not in q_lower
        is_ocean = "ocean" in q_lower and "land" not in q_lower
        ds_id = "temp_global_land_annual" if is_land else ("temp_global_ocean_annual" if is_ocean else "temp_global_annual")
        meta = store.get_metadata(ds_id)
        assert meta is not None
        df = store.get_dataframe(ds_id, year_start=start_year)
        res = compute_series_stats(df)
        st = res["stats"]
        comp = compute_period_comparison(df, split_years=30)

        chart = {
            "title": f"{meta['title']}" + (f" (From {start_year})" if start_year else ""),
            "subtitle": f"Baseline: {meta.get('baseline_period', '1901–2000')} | Source: NOAA NCEI",
            "chart_kind": "line",
            "x_title": "Year",
            "y_title": "Temperature Anomaly (°C)",
            "units": "°C anomaly",
            "traces": [
                {"name": "Observed Annual Anomaly", "type": "scatter", "mode": "lines+markers", "x": df["year"].tolist(), "y": df["value"].round(3).tolist(), "color": "#22d3ee"},
                {"name": f"Linear Trend ({st['slope_per_decade']:+.2f} °C/decade)", "type": "scatter", "mode": "lines", "x": df["year"].tolist(), "y": [p["y"] for p in res["trendline"]], "color": "#f97316", "dash": "dash"},
            ],
            "annotation": f"Hottest year in window: {st['max_date']} ({st['max_value']:+.2f} °C)",
        }

        # Bonus comparison chart: Land vs Ocean when asking generally
        sec_chart = None
        ds_used = [meta]
        if ds_id == "temp_global_annual":
            m_land = store.get_metadata("temp_global_land_annual")
            m_ocean = store.get_metadata("temp_global_ocean_annual")
            if m_land and m_ocean:
                df_l = store.get_dataframe("temp_global_land_annual", year_start=max(start_year or 1950, 1950))
                df_o = store.get_dataframe("temp_global_ocean_annual", year_start=max(start_year or 1950, 1950))
                sec_chart = {
                    "title": "Land vs Ocean Warming Contrast (1950–Present)",
                    "subtitle": "Class 11 Physics link: lower specific heat capacity causes land to warm faster than oceans",
                    "chart_kind": "line",
                    "x_title": "Year",
                    "y_title": "Temperature Anomaly (°C)",
                    "units": "°C anomaly",
                    "traces": [
                        {"name": "Land Surface", "type": "scatter", "mode": "lines", "x": df_l["year"].tolist(), "y": df_l["value"].round(3).tolist(), "color": "#fb7185"},
                        {"name": "Ocean Surface", "type": "scatter", "mode": "lines", "x": df_o["year"].tolist(), "y": df_o["value"].round(3).tolist(), "color": "#38bdf8"},
                    ],
                }
                ds_used.extend([m_land, m_ocean])

        top5 = df.sort_values("value", ascending=False).head(5)
        top_str = ", ".join(f"{int(r['year'])} ({r['value']:+.2f} °C)" for _, r in top5.iterrows())

        base = {
            "investigation_id": inv_id,
            "question": question,
            "supported": True,
            "topic": topic,
            "topic_label": "Global Surface Temperature Trend",
            "variables_required": ["Annual surface temperature anomaly (°C)", "Linear regression slope (°C/decade)", "Baseline period comparison"],
            "summary_answer": (
                f"Yes — the NOAA observational record shows a clear {st['direction']} trend of {st['slope_per_decade']:+.3f} °C/decade "
                f"from {st['start_date']} to {st['end_date']}, with the warmest year reaching {st['max_value']:+.2f} °C in {st['max_date']}."
            ),
            "student_explanation": (
                f"Scientists measure temperature *anomalies* (how far a year sits above or below the {meta.get('baseline_period', '1901–2000')} average) "
                f"so readings from mountains, deserts, and oceans stay comparable. Between {st['start_date']} and {st['end_date']}, "
                f"the average shifted from {comp.get('early_mean', st['start_value']):+.2f} °C ({comp.get('early_range', st['start_date'])}) "
                f"to {comp.get('late_mean', st['end_value']):+.2f} °C ({comp.get('late_range', st['end_date'])}). "
                "The five warmest years in this window are: " + top_str + ". "
                "Also check the Land vs Ocean comparison chart below: soil and rock have a much lower specific heat capacity than water, "
                "so continents warm noticeably faster than ocean surfaces!"
            ),
            "evidence": {
                "observed_facts": [
                    f"Linear best-fit trend across {st['sample_size']} years ({st['start_date']}–{st['end_date']}): {st['slope_per_decade']:+.3f} °C/decade (R² = {st['r_squared']:.3f}).",
                    f"Warmest recorded year in selected range: {st['max_date']} at {st['max_value']:+.2f} °C; coolest: {st['min_date']} at {st['min_value']:+.2f} °C.",
                    f"Net shift from earliest value ({st['start_value']:+.2f} °C in {st['start_date']}) to latest ({st['end_value']:+.2f} °C in {st['end_date']}).",
                ],
                "possible_interpretations": [
                    "A sustained positive anomaly trend over multiple decades indicates a net energy imbalance where Earth absorbs slightly more energy than it radiates back to space.",
                    "Short-term zig-zags lasting 1–3 years (e.g., dips or sharp spikes like 2023–2024) are consistent with natural ocean-atmosphere cycles such as El Niño/La Niña.",
                ],
                "hypotheses": [
                    "Rising long-lived greenhouse gases (CO₂, CH₄, N₂O) trap extra outgoing infrared radiation — testable by comparing temperature directly with NOAA CO₂ data.",
                    "Changes in solar output might explain part of the warming — testable by comparing sunspot cycles since 1950.",
                ],
                "cannot_be_established": [
                    "This single temperature curve alone cannot prove the exact cause of warming without comparing radiative drivers (CO₂, solar activity, aerosols).",
                    "Global averages cannot tell you the exact weather or temperature change in one specific Indian town on a given day.",
                ],
            },
            "datasets_used": ds_used,
            "key_stats": [
                {"label": "Warming Rate", "value": f"{st['slope_per_decade']:+.3f} °C / decade", "detail": f"R² = {st['r_squared']:.3f}"},
                {"label": "Warmest Year", "value": f"{st['max_value']:+.2f} °C", "detail": f"Year {st['max_date']}"},
                {"label": "Coolest Year", "value": f"{st['min_value']:+.2f} °C", "detail": f"Year {st['min_date']}"},
                {"label": "Observations", "value": f"{st['sample_size']} years", "detail": f"{st['start_date']}–{st['end_date']}"},
            ],
            "chart": chart,
            "secondary_chart": sec_chart,
            "follow_up_questions": [
                "Is there a relationship between temperature and CO2?",
                "What about global temperature since 1980?",
                "Can solar activity explain recent global warming?",
            ],
            "suggested_investigations": [s for s in SUGGESTED_INVESTIGATIONS if s["title"] != "Is Earth's temperature increasing?"][:4],
            "glossary": [
                {"term": "Temperature Anomaly", "definition": "Difference from a long-term average baseline (NOAA uses 1901–2000)."},
                {"term": "Specific Heat Capacity", "definition": "Energy needed to warm 1 kg by 1 K; high in oceans, low in rocks/soil."},
                {"term": "R² (Coefficient of Determination)", "definition": "Fraction of variation in the data captured by a straight trend line (0 to 1)."},
            ],
        }
        base = _apply_ai_override(base, {"question": question, "topic": topic, "dataset": meta["title"], "stats": st, "period_comparison": comp, "top_5_years": top_str})
        base["pipeline"] = _pipeline_steps(base["topic_label"], base["variables_required"], [d["title"] for d in ds_used], sum(d["row_count"] for d in ds_used), chart["title"], base["explanation_engine_label"])
        return base

    # ------------------------------------------------------------------
    # 2. ATMOSPHERIC CO2
    # ------------------------------------------------------------------
    if topic == "co2_trend":
        meta = store.get_metadata("co2_mauna_loa_monthly")
        assert meta is not None
        df = store.get_dataframe("co2_mauna_loa_monthly", year_start=start_year)
        res = compute_series_stats(df)
        st = res["stats"]
        # Calculate typical seasonal peak-to-trough swing from last 10 full years
        recent = df[df["year"] >= max(int(df["year"].max()) - 10, int(df["year"].min()))]
        by_yr_amp = recent.groupby("year")["value"].agg(lambda s: s.max() - s.min())
        avg_amp = round(float(by_yr_amp.mean()), 2) if not by_yr_amp.empty else 0.0

        traces = [
            {"name": "Monthly Mean CO₂ (ppm)", "type": "scatter", "mode": "lines", "x": df["date"].tolist(), "y": df["value"].round(2).tolist(), "color": "#22d3ee"},
        ]
        if "secondary_value" in df.columns and df["secondary_value"].notna().any():
            traces.append({"name": "Deseasonalized Trend (ppm)", "type": "scatter", "mode": "lines", "x": df["date"].tolist(), "y": df["secondary_value"].round(2).tolist(), "color": "#f59e0b", "dash": "dash"})

        chart = {
            "title": "Atmospheric CO₂ Concentration — Mauna Loa Keeling Curve",
            "subtitle": f"Dry-air mole fraction in ppm | {st['start_date']} to {st['end_date']}",
            "chart_kind": "line",
            "x_title": "Month",
            "y_title": "CO₂ Concentration (ppm)",
            "units": "ppm",
            "traces": traces,
            "annotation": f"Total rise: {st['change_total']:+.1f} ppm | Seasonal swing ≈ {avg_amp:.1f} ppm",
        }
        base = {
            "investigation_id": inv_id,
            "question": question,
            "supported": True,
            "topic": topic,
            "topic_label": "Atmospheric CO₂ & The Keeling Curve",
            "variables_required": ["Monthly dry-air CO₂ mole fraction (ppm)", "Deseasonalized trend (ppm)", "Annual seasonal amplitude (ppm)"],
            "summary_answer": (
                f"Atmospheric CO₂ at Mauna Loa climbed from {st['start_value']:.2f} ppm ({st['start_date']}) to "
                f"{st['end_value']:.2f} ppm ({st['end_date']}), rising by {st['change_total']:+.2f} ppm "
                f"(+{st['change_percent']:.1f}%) at an average linear rate of {st['slope_per_decade']:+.2f} ppm/decade."
            ),
            "student_explanation": (
                "The unit **ppm** (parts per million) counts how many molecules in every 1,000,000 dry air molecules are CO₂. "
                f"Look closely at the wavy cyan line: every year it oscillates by roughly {avg_amp:.1f} ppm! That heartbeat is Earth's biosphere breathing — "
                "during Northern Hemisphere spring and summer, forests absorb CO₂ via photosynthesis (line dips), and in autumn/winter, decomposition and respiration release CO₂ (line peaks). "
                "Meanwhile, the smooth amber trend line strips out that seasonal cycle to show the relentless long-term climb."
            ),
            "evidence": {
                "observed_facts": [
                    f"Earliest observation in window: {st['start_value']:.2f} ppm ({st['start_date']}); latest: {st['end_value']:.2f} ppm ({st['end_date']}).",
                    f"Average linear rate of increase: {st['slope_per_decade']:+.2f} ppm/decade (R² = {st['r_squared']:.4f}).",
                    f"Mean annual seasonal peak-to-trough amplitude (recent decade): ~{avg_amp:.2f} ppm.",
                ],
                "possible_interpretations": [
                    "The repeating seasonal oscillation aligns with Northern Hemisphere terrestrial photosynthesis and respiration.",
                    "The slightly upward-curving slope indicates that atmospheric CO₂ has accumulated faster in recent decades than in the 1960s.",
                ],
                "hypotheses": [
                    "The extra CO₂ may be altering Earth's infrared heat trapping and correlating with rising global temperatures — test this directly in EXPLORA!",
                ],
                "cannot_be_established": [
                    "Concentration data alone does not chemically fingerprint the carbon source (isotopic ¹³C/¹²C and ¹⁴C measurements and fossil-fuel inventories provide that proof).",
                    "Mauna Loa represents well-mixed free-tropospheric air; a busy city intersection can read much higher locally.",
                ],
            },
            "datasets_used": [meta],
            "key_stats": [
                {"label": "Latest Reading", "value": f"{st['end_value']:.2f} ppm", "detail": st["end_date"]},
                {"label": "Total Increase", "value": f"{st['change_total']:+.2f} ppm", "detail": f"+{st['change_percent']:.1f}%"},
                {"label": "Growth Rate", "value": f"{st['slope_per_decade']:+.2f} ppm/dec", "detail": f"R² = {st['r_squared']:.3f}"},
                {"label": "Seasonal Swing", "value": f"~{avg_amp:.1f} ppm", "detail": "Photosynthesis cycle"},
            ],
            "chart": chart,
            "secondary_chart": None,
            "follow_up_questions": [
                "Is there a relationship between temperature and CO2?",
                "How is methane changing compared with CO2?",
                "How has atmospheric CO2 changed since 2000?",
            ],
            "suggested_investigations": SUGGESTED_INVESTIGATIONS[2:6],
            "glossary": [
                {"term": "ppm", "definition": "Parts per million by mole fraction in dry air."},
                {"term": "Keeling Curve", "definition": "Longest continuous direct atmospheric CO₂ record (Mauna Loa, since 1958)."},
                {"term": "Deseasonalized Trend", "definition": "Smooth curve removing the yearly summer/winter plant cycle."},
            ],
        }
        base = _apply_ai_override(base, {"question": question, "topic": topic, "dataset": meta["title"], "stats": st, "seasonal_amplitude_ppm": avg_amp})
        base["pipeline"] = _pipeline_steps(base["topic_label"], base["variables_required"], [meta["title"]], st["sample_size"], chart["title"], base["explanation_engine_label"])
        return base

    # ------------------------------------------------------------------
    # 3. CROSS-DATASET: TEMPERATURE VS CO2
    # ------------------------------------------------------------------
    if topic == "temp_co2_correlation":
        m_temp = store.get_metadata("temp_global_annual")
        m_co2 = store.get_metadata("co2_mauna_loa_annual")
        assert m_temp and m_co2
        df_t = store.get_dataframe("temp_global_annual", year_start=start_year)
        df_c = store.get_dataframe("co2_mauna_loa_annual", year_start=start_year)
        corr = compute_correlation(df_c, df_t, key_col="year")

        scatter_chart = {
            "title": f"Global Temperature Anomaly vs Atmospheric CO₂ ({corr['start_year']}–{corr['end_year']})",
            "subtitle": f"Pearson r = {corr['r']:+.3f} | R² = {corr['r_squared']:.3f} | n = {corr['n']} overlapping years",
            "chart_kind": "scatter",
            "x_title": "Annual Mean CO₂ Concentration (ppm)",
            "y_title": "Global Temperature Anomaly (°C)",
            "units": "°C vs ppm",
            "traces": [
                {"name": "Observed Year (CO₂, Temp)", "type": "scatter", "mode": "markers", "x": corr["x"], "y": corr["y"], "color": "#22d3ee"},
                {"name": f"Linear Fit ({corr['slope']*100:+.2f} °C per 100 ppm)", "type": "scatter", "mode": "lines", "x": corr["line_x"], "y": corr["line_y"], "color": "#f97316", "dash": "dash"},
            ],
            "annotation": f"r = {corr['r']:+.3f} ({corr['strength']} {corr['sign']} correlation)",
        }

        dual_chart = {
            "title": f"Dual Time Series: CO₂ & Temperature Together ({corr['start_year']}–{corr['end_year']})",
            "subtitle": "Aligned by calendar year to visually inspect co-movement over time",
            "chart_kind": "dual_line",
            "x_title": "Year",
            "y_title": "CO₂ Concentration (ppm)",
            "y2_title": "Temperature Anomaly (°C)",
            "units": "ppm | °C",
            "traces": [
                {"name": "Mauna Loa CO₂ (ppm)", "type": "scatter", "mode": "lines", "x": corr["years"], "y": corr["x"], "color": "#38bdf8", "yaxis": "y"},
                {"name": "Global Temp Anomaly (°C)", "type": "scatter", "mode": "lines+markers", "x": corr["years"], "y": corr["y"], "color": "#fb7185", "yaxis": "y2"},
            ],
        }

        base = {
            "investigation_id": inv_id,
            "question": question,
            "supported": True,
            "topic": topic,
            "topic_label": "Temperature vs Atmospheric CO₂ Relationship",
            "variables_required": ["Annual CO₂ concentration (ppm)", "Annual global temperature anomaly (°C)", "Pearson r & R²", "Linear regression slope"],
            "summary_answer": (
                f"Yes — across {corr['n']} overlapping years ({corr['start_year']}–{corr['end_year']}), atmospheric CO₂ and global temperature anomaly show a "
                f"**{corr['strength']} {corr['sign']} correlation** (r = {corr['r']:+.3f}, R² = {corr['r_squared']:.3f}). "
                "Crucially, correlation alone does NOT prove causation — physicists establish causation using infrared absorption and energy-budget experiments."
            ),
            "student_explanation": (
                f"We aligned NOAA's annual Mauna Loa CO₂ record (ppm) with NOAA's global surface temperature anomaly (°C) for every matching year "
                f"from {corr['start_year']} to {corr['end_year']}. The straight-line fit rises at roughly **{corr['slope']*100:+.2f} °C per 100 ppm** of CO₂, "
                f"explaining **{corr['r_squared']*100:.1f}%** of the year-to-year statistical variance in temperature! "
                "Always think like a scientist: two graphs climbing together can happen by coincidence or a hidden third variable. "
                "Here, CO₂'s physical link to warming comes from Class 11–12 Chemistry & Physics: asymmetric CO₂ molecular vibrations absorb outgoing infrared radiation (the greenhouse effect)."
            ),
            "evidence": {
                "observed_facts": [
                    f"Exact annual overlap: {corr['n']} years ({corr['start_year']}–{corr['end_year']}).",
                    f"Pearson correlation coefficient r = {corr['r']:+.4f} ({corr['strength']} {corr['sign']}); R² = {corr['r_squared']:.4f}.",
                    f"Empirical linear slope: {corr['slope']:+.5f} °C/ppm ({corr['slope']*100:+.2f} °C per 100 ppm).",
                ],
                "possible_interpretations": [
                    "Higher atmospheric CO₂ concentrations coincide strongly with higher global surface temperatures across more than six decades.",
                    "Vertical scatter above/below the regression line (~1 − R²) reflects natural internal climate variability (like El Niño, La Niña, volcanic aerosols) and other greenhouse gases.",
                ],
                "hypotheses": [
                    "If CO₂ drives warming via infrared trapping, then non-CO₂ solar output should fail to match the post-1970 rise (test this next!).",
                    "Note: in reality, climate sensitivity scales roughly logarithmically with CO₂ concentration (radiative forcing ∝ ln(C/C₀)), not purely linearly.",
                ],
                "cannot_be_established": [
                    "Statistical correlation (r) ALONE cannot prove causation or isolate CO₂'s exact share from CH₄, N₂O, water-vapour feedback, land-use change, or sulphate aerosols.",
                    "This simple linear fit must NOT be extrapolated recklessly to extreme CO₂ levels without full radiative-convective physics models.",
                ],
            },
            "datasets_used": [m_co2, m_temp],
            "key_stats": [
                {"label": "Pearson r", "value": f"{corr['r']:+.3f}", "detail": f"{corr['strength'].title()} {corr['sign']}"},
                {"label": "R² Variance", "value": f"{corr['r_squared']*100:.1f}%", "detail": "Linear fit explained"},
                {"label": "Empirical Slope", "value": f"{corr['slope']*100:+.2f} °C", "detail": "per +100 ppm CO₂"},
                {"label": "Overlap Window", "value": f"{corr['n']} years", "detail": f"{corr['start_year']}–{corr['end_year']}"},
            ],
            "chart": scatter_chart,
            "secondary_chart": dual_chart,
            "follow_up_questions": [
                "Can solar activity explain recent global warming?",
                "How is methane changing compared with CO2?",
                "How is ocean heat content changing?",
            ],
            "suggested_investigations": SUGGESTED_INVESTIGATIONS[3:7],
            "glossary": [
                {"term": "Pearson Correlation (r)", "definition": "Measures linear association from −1 (perfect negative) to +1 (perfect positive); 0 means no linear link."},
                {"term": "Correlation vs Causation", "definition": "Two variables moving together does not automatically prove one causes the other; physical mechanism is required."},
                {"term": "Radiative Forcing", "definition": "Change in Earth's energy balance (W/m²) caused by adding greenhouse gases or altering sunlight."},
            ],
        }
        base = _apply_ai_override(base, {"question": question, "topic": topic, "datasets": [m_co2["title"], m_temp["title"]], "correlation": {k: v for k, v in corr.items() if k not in ("years", "x", "y", "line_x", "line_y")}})
        base["pipeline"] = _pipeline_steps(base["topic_label"], base["variables_required"], [m_co2["title"], m_temp["title"]], corr["n"] * 2, scatter_chart["title"], base["explanation_engine_label"])
        return base

    # ------------------------------------------------------------------
    # 4. CROSS-DATASET: SOLAR ACTIVITY VS TEMPERATURE (HYPOTHESIS TEST!)
    # ------------------------------------------------------------------
    if topic == "temp_vs_solar":
        m_temp = store.get_metadata("temp_global_annual")
        m_sol = store.get_metadata("solar_sunspots_yearly")
        assert m_temp and m_sol
        sy = start_year or 1950
        df_t = store.get_dataframe("temp_global_annual", year_start=sy)
        df_s = store.get_dataframe("solar_sunspots_yearly", year_start=sy)
        corr = compute_correlation(df_s, df_t, key_col="year")
        st_sol = compute_series_stats(df_s)["stats"]
        st_temp = compute_series_stats(df_t)["stats"]

        dual_chart = {
            "title": f"Solar Sunspot Activity vs Global Temperature ({corr['start_year']}–{corr['end_year']})",
            "subtitle": f"Pearson r = {corr['r']:+.3f} (R² = {corr['r_squared']:.3f}) — notice how the curves diverge after 1970!",
            "chart_kind": "dual_line",
            "x_title": "Year",
            "y_title": "Yearly Mean Sunspot Number",
            "y2_title": "Temperature Anomaly (°C)",
            "units": "sunspots | °C",
            "traces": [
                {"name": "Sunspot Number (SILSO)", "type": "scatter", "mode": "lines", "x": corr["years"], "y": corr["x"], "color": "#f59e0b", "yaxis": "y"},
                {"name": "Global Temp Anomaly (°C)", "type": "scatter", "mode": "lines+markers", "x": corr["years"], "y": corr["y"], "color": "#fb7185", "yaxis": "y2"},
            ],
            "annotation": f"Solar trend: {st_sol['slope_per_decade']:+.1f}/dec | Temp trend: {st_temp['slope_per_decade']:+.3f} °C/dec",
        }
        scatter_chart = {
            "title": f"Scatter Check: Temperature Anomaly vs Sunspot Count ({corr['start_year']}–{corr['end_year']})",
            "subtitle": "Weak/scattered points show sunspot number does not track the modern warming climb",
            "chart_kind": "scatter",
            "x_title": "Yearly Mean Sunspot Number",
            "y_title": "Global Temperature Anomaly (°C)",
            "units": "°C vs sunspots",
            "traces": [
                {"name": "Observed Year", "type": "scatter", "mode": "markers", "x": corr["x"], "y": corr["y"], "color": "#f59e0b"},
                {"name": "Linear Fit", "type": "scatter", "mode": "lines", "x": corr["line_x"], "y": corr["line_y"], "color": "#22d3ee", "dash": "dash"},
            ],
        }

        base = {
            "investigation_id": inv_id,
            "question": question,
            "supported": True,
            "topic": topic,
            "topic_label": "Testing the Solar Hypothesis vs Modern Warming",
            "variables_required": ["Yearly Sunspot Number (SILSO)", "Global Temperature Anomaly (°C)", "Pearson r & opposing trend slopes"],
            "summary_answer": (
                f"No — across {corr['start_year']}–{corr['end_year']}, sunspot activity shows a **{corr['strength']} {corr['sign']} correlation** "
                f"(r = {corr['r']:+.3f}, R² = {corr['r_squared']:.3f}) with global temperature. "
                f"While global temperature rose at {st_temp['slope_per_decade']:+.3f} °C/decade, sunspot activity trended at {st_sol['slope_per_decade']:+.1f} sunspots/decade — failing to explain recent warming."
            ),
            "student_explanation": (
                "A great scientist always tests alternative hypotheses! One common question is: *'Could the Sun just be getting brighter?'* "
                f"When we plot WDC-SILSO sunspot counts against NOAA temperature from {corr['start_year']} to {corr['end_year']}, "
                "sunspots simply rise and fall every ~11 years and actually reached slightly *lower* peaks in recent cycles compared with 1957–58 (Cycle 19). "
                "Yet Earth's temperature climbed sharply right through both solar peaks AND solar minima — directly contradicting a purely solar explanation."
            ),
            "evidence": {
                "observed_facts": [
                    f"Over {corr['start_year']}–{corr['end_year']} ({corr['n']} years), Pearson r = {corr['r']:+.3f} and R² = {corr['r_squared']:.3f}.",
                    f"Temperature linear trend: {st_temp['slope_per_decade']:+.3f} °C/decade; Sunspot linear trend: {st_sol['slope_per_decade']:+.2f} sunspots/decade.",
                    "Earth recorded its warmest years in the 2020s even though Cycle 24/25 solar activity did not exceed mid-20th-century peaks.",
                ],
                "possible_interpretations": [
                    "The ~11-year solar cycle only adds a very small natural ripple to Earth's energy budget, completely dwarfed by modern long-term warming.",
                ],
                "hypotheses": [
                    "Internal greenhouse-gas radiative forcing (CO₂, CH₄, N₂O) matches the sustained warming trend much more closely than solar activity.",
                ],
                "cannot_be_established": [
                    "Sunspot number is an indirect proxy for magnetic activity, not a direct W/m² satellite radiometer reading (though direct satellite TSI since 1978 confirms ~0.1% cycle variation).",
                    "This comparison does not rule out tiny solar effects on regional weather or historical pre-industrial centuries.",
                ],
            },
            "datasets_used": [m_sol, m_temp],
            "key_stats": [
                {"label": "Solar–Temp r", "value": f"{corr['r']:+.3f}", "detail": f"R² = {corr['r_squared']*100:.1f}%"},
                {"label": "Temp Trend", "value": f"{st_temp['slope_per_decade']:+.3f} °C/dec", "detail": f"{corr['start_year']}–{corr['end_year']}"},
                {"label": "Sunspot Trend", "value": f"{st_sol['slope_per_decade']:+.1f} /dec", "detail": "Cyclical / declining"},
                {"label": "Overlap Years", "value": f"{corr['n']} years", "detail": "Matched annually"},
            ],
            "chart": dual_chart,
            "secondary_chart": scatter_chart,
            "follow_up_questions": [
                "Is there a relationship between temperature and CO2?",
                "How does solar activity change over time?",
                "Is Earth's temperature increasing?",
            ],
            "suggested_investigations": SUGGESTED_INVESTIGATIONS[:4],
            "glossary": [
                {"term": "Alternative Hypothesis", "definition": "A competing scientific explanation tested directly against observational data."},
                {"term": "Solar Cycle (Schwabe)", "definition": "The ~11-year periodic oscillation in solar magnetic spots and flares."},
                {"term": "Total Solar Irradiance (TSI)", "definition": "Solar power reaching Earth's upper atmosphere (~1,361 W/m²)."},
            ],
        }
        base = _apply_ai_override(base, {"question": question, "topic": topic, "solar_stats": st_sol, "temp_stats": st_temp, "correlation": {k: v for k, v in corr.items() if k not in ("years", "x", "y", "line_x", "line_y")}})
        base["pipeline"] = _pipeline_steps(base["topic_label"], base["variables_required"], [m_sol["title"], m_temp["title"]], corr["n"] * 2, dual_chart["title"], base["explanation_engine_label"])
        return base

    # ------------------------------------------------------------------
    # 5. SOLAR ACTIVITY CYCLES
    # ------------------------------------------------------------------
    if topic == "solar_cycles":
        meta = store.get_metadata("solar_sunspots_yearly")
        assert meta is not None
        df = store.get_dataframe("solar_sunspots_yearly", year_start=start_year)
        res = compute_series_stats(df)
        st = res["stats"]
        cyc = detect_solar_cycles(df)

        chart = {
            "title": "International Sunspot Number — Yearly Mean (WDC-SILSO)",
            "subtitle": f"Detected {cyc['peak_count']} solar maxima | Average cycle spacing ≈ {cyc['avg_cycle_years']} years",
            "chart_kind": "line",
            "x_title": "Year",
            "y_title": "Sunspot Number (dimensionless index)",
            "units": "sunspot number",
            "traces": [
                {"name": "Yearly Mean Sunspot Number", "type": "scatter", "mode": "lines", "x": df["year"].tolist(), "y": df["value"].round(1).tolist(), "color": "#f59e0b", "fill": "tozeroy"},
                {"name": "Detected Solar Maxima", "type": "scatter", "mode": "markers", "x": [p["year"] for p in cyc["peaks"]], "y": [p["value"] for p in cyc["peaks"]], "color": "#22d3ee"},
            ],
            "annotation": f"Highest peak: {cyc['highest_peak']['value']} in {cyc['highest_peak']['year']}" if cyc["highest_peak"] else None,
        }
        base = {
            "investigation_id": inv_id,
            "question": question,
            "supported": True,
            "topic": topic,
            "topic_label": "Solar Activity & The ~11-Year Schwabe Cycle",
            "variables_required": ["Yearly Sunspot Number (SILSO index)", "Peak-to-peak cycle period (years)", "Cycle amplitude variation"],
            "summary_answer": (
                f"Solar activity rises and falls in a remarkably regular magnetic cycle averaging **{cyc['avg_cycle_years']} years** "
                f"(ranging from {cyc['min_cycle_years']} to {cyc['max_cycle_years']} years across {cyc['peak_count']} detected peaks between {st['start_date']} and {st['end_date']})."
            ),
            "student_explanation": (
                "Sunspots are cooler, darker magnetic regions on the Sun's visible surface (photosphere). "
                "Using NumPy peak detection across WDC-SILSO's 300+ year archive, we spotted **"
                f"{cyc['peak_count']} major solar maxima**, with the strongest peak reaching **{cyc['highest_peak']['value']}** in **{cyc['highest_peak']['year']}**! "
                "Notice also the quiet spell around 1800–1830 (the Dalton Minimum), showing that cycle heights themselves slowly wax and wane."
            ),
            "evidence": {
                "observed_facts": [
                    f"Detected {cyc['peak_count']} solar maxima between {st['start_date']} and {st['end_date']}.",
                    f"Mean peak-to-peak spacing: {cyc['avg_cycle_years']} years (min: {cyc['min_cycle_years']} yr, max: {cyc['max_cycle_years']} yr).",
                    f"Maximum recorded yearly value: {st['max_value']:.1f} ({st['max_date']}); minimum: {st['min_value']:.1f} ({st['min_date']}).",
                ],
                "possible_interpretations": [
                    "Periodic solar activity reflects the Sun's internal magnetic dynamo flipping polarity roughly every 11 years (full 22-year Hale magnetic cycle).",
                ],
                "hypotheses": [
                    "Stronger solar maxima slightly raise ultraviolet output and space-weather storm frequency, affecting Earth's upper atmosphere (thermosphere).",
                ],
                "cannot_be_established": [
                    "Pre-1849 historical sunspot counts rely on manual telescope drawings and carry higher observational uncertainty than modern observatories.",
                    "Sunspot counts do NOT measure Total Solar Irradiance (W/m²) directly.",
                ],
            },
            "datasets_used": [meta],
            "key_stats": [
                {"label": "Avg Solar Cycle", "value": f"{cyc['avg_cycle_years']} years", "detail": f"Range {cyc['min_cycle_years']}–{cyc['max_cycle_years']} yr"},
                {"label": "Detected Peaks", "value": str(cyc["peak_count"]), "detail": f"{st['start_date']}–{st['end_date']}"},
                {"label": "Highest Peak", "value": f"{cyc['highest_peak']['value']}" if cyc["highest_peak"] else "N/A", "detail": f"Year {cyc['highest_peak']['year']}" if cyc["highest_peak"] else ""},
                {"label": "Overall Mean", "value": f"{st['mean_value']:.1f}", "detail": "Sunspot index"},
            ],
            "chart": chart,
            "secondary_chart": None,
            "follow_up_questions": [
                "Can solar activity explain recent global warming?",
                "How does solar activity change since 1950?",
                "Is Earth's temperature increasing?",
            ],
            "suggested_investigations": SUGGESTED_INVESTIGATIONS[:4],
            "glossary": [
                {"term": "Schwabe Cycle", "definition": "The ~11-year rise and fall in the number of visible sunspots."},
                {"term": "Solar Maximum / Minimum", "definition": "The peak (most active) and trough (quietest) phases of a solar cycle."},
            ],
        }
        base = _apply_ai_override(base, {"question": question, "topic": topic, "stats": st, "solar_cycles": cyc})
        base["pipeline"] = _pipeline_steps(base["topic_label"], base["variables_required"], [meta["title"]], st["sample_size"], chart["title"], base["explanation_engine_label"])
        return base

    # ------------------------------------------------------------------
    # 6. RAINFALL VARIABILITY (INDIA — NASA POWER)
    # ------------------------------------------------------------------
    if topic == "rainfall_variability":
        meta_ann = store.get_metadata("rainfall_india_annual")
        meta_mon = store.get_metadata("rainfall_india_monthly")
        assert meta_ann and meta_mon
        city1 = cities_found[0] if cities_found else "mumbai"
        city2 = cities_found[1] if len(cities_found) > 1 else None
        if city1 not in ("mumbai", "delhi", "bengaluru", "chennai", "cherrapunji", "jaipur", "leh"):
            city1 = "mumbai"
        if city2 and city2 not in ("mumbai", "delhi", "bengaluru", "chennai", "cherrapunji", "jaipur", "leh"):
            city2 = None

        df_a = store.get_dataframe("rainfall_india_annual", city=city1, year_start=start_year)
        res = compute_series_stats(df_a)
        st = res["stats"]
        var = compute_variability_metrics(df_a)

        traces = [
            {"name": f"{CITY_LABELS[city1]} Annual Rainfall (mm)", "type": "bar", "x": df_a["year"].tolist(), "y": df_a["value"].round(1).tolist(), "color": "#38bdf8"},
        ]
        if city2 and city2 != city1:
            df_a2 = store.get_dataframe("rainfall_india_annual", city=city2, year_start=start_year)
            traces.append({"name": f"{CITY_LABELS[city2]} Annual Rainfall (mm)", "type": "bar", "x": df_a2["year"].tolist(), "y": df_a2["value"].round(1).tolist(), "color": "#a78bfa"})

        chart = {
            "title": f"Annual Rainfall Variability — {CITY_LABELS[city1]}" + (f" vs {CITY_LABELS[city2]}" if city2 else "") + " (NASA POWER)",
            "subtitle": f"Mean = {var['mean']} mm/yr | Std Dev = ±{var['std_dev']} mm | CV = {var['cv_percent']}%",
            "chart_kind": "bar",
            "x_title": "Year",
            "y_title": "Annual Total Rainfall (mm/year)",
            "units": "mm/year",
            "traces": traces,
            "annotation": f"Wettest: {st['max_date']} ({st['max_value']:.0f} mm) | Driest: {st['min_date']} ({st['min_value']:.0f} mm)",
        }

        # Monthly climatology comparison (shows SW vs NE monsoon!)
        df_m = store.get_dataframe("rainfall_india_monthly", city=city1)
        m_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
        m_means = df_m.groupby("month")["value"].mean().reindex(range(1, 13)).fillna(0).round(1).tolist()
        sec_traces = [{"name": f"{CITY_LABELS[city1]} Avg Monthly (mm)", "type": "bar", "x": m_names, "y": m_means, "color": "#22d3ee"}]
        if city2 and city2 != city1:
            df_m2 = store.get_dataframe("rainfall_india_monthly", city=city2)
            m_means2 = df_m2.groupby("month")["value"].mean().reindex(range(1, 13)).fillna(0).round(1).tolist()
            sec_traces.append({"name": f"{CITY_LABELS[city2]} Avg Monthly (mm)", "type": "bar", "x": m_names, "y": m_means2, "color": "#f472b6"})
        elif city1 != "chennai":
            df_mc = store.get_dataframe("rainfall_india_monthly", city="chennai")
            sec_traces.append({"name": "Chennai Avg Monthly (NE Monsoon contrast)", "type": "scatter", "mode": "lines+markers", "x": m_names, "y": df_mc.groupby("month")["value"].mean().reindex(range(1, 13)).fillna(0).round(1).tolist(), "color": "#f59e0b"})

        sec_chart = {
            "title": "Seasonal Monsoon Profile (25-Year Monthly Average)",
            "subtitle": "Compare Southwest Monsoon peak (Jun–Sep) vs Chennai's Northeast Monsoon peak (Oct–Dec)",
            "chart_kind": "bar",
            "x_title": "Month",
            "y_title": "Mean Monthly Rainfall (mm/month)",
            "units": "mm/month",
            "traces": sec_traces,
        }

        base = {
            "investigation_id": inv_id,
            "question": question,
            "supported": True,
            "topic": topic,
            "topic_label": f"Rainfall & Monsoon Variability — {CITY_LABELS[city1]}",
            "variables_required": ["Annual precipitation total (mm/year)", "Standard deviation & Coefficient of Variation (%)", "Monthly seasonal profile (mm/month)"],
            "summary_answer": (
                f"Yes — rainfall in {CITY_LABELS[city1]} varies substantially from year to year! Between {st['start_date']} and {st['end_date']}, "
                f"it ranged from **{st['min_value']:.0f} mm ({st['min_date']})** to **{st['max_value']:.0f} mm ({st['max_date']})**, "
                f"with a mean of **{var['mean']:.0f} mm/year** and a coefficient of variation of **{var['cv_percent']}%**."
            ),
            "student_explanation": (
                "Remember: **1 mm of rainfall equals 1 litre of water per square metre of ground.** "
                f"In {CITY_LABELS[city1]}, the spread between the driest and wettest year is **{var['range']:.0f} mm** — that's a massive difference for reservoirs, agriculture, and city flooding! "
                "The seasonal profile below connects straight to Class 11 Geography: most of India peaks during the **June–September Southwest Monsoon**, "
                "whereas **Chennai** receives its main rain during the **October–December Northeast (retreating) Monsoon**."
            ),
            "evidence": {
                "observed_facts": [
                    f"Mean annual rainfall ({CITY_LABELS[city1]}, {st['start_date']}–{st['end_date']}): {var['mean']:.1f} mm/yr (±{var['std_dev']:.1f} mm SD).",
                    f"Wettest year: {st['max_date']} ({st['max_value']:.1f} mm); driest year: {st['min_date']} ({st['min_value']:.1f} mm); total range: {var['range']:.1f} mm.",
                    f"Linear trend over {st['sample_size']} years: {st['slope_per_decade']:+.1f} mm/decade (R² = {st['r_squared']:.3f} — note high year-to-year noise).",
                ],
                "possible_interpretations": [
                    "Large inter-annual swings reflect shifting monsoon drivers such as El Niño/La Niña, Indian Ocean Dipole (IOD), and moisture transport.",
                ],
                "hypotheses": [
                    "Warmer oceans may increase moisture availability (Clausius–Clapeyron relation), potentially intensifying extreme rain bursts even if total annual rainfall fluctuates.",
                ],
                "cannot_be_established": [
                    "A 25-year gridded reanalysis record (~50 km cell) is often too short to confirm a long-term climate trend amid strong natural monsoon noise.",
                    "Annual totals cannot distinguish between steady drizzle spread over months vs one destructive cloudburst day.",
                ],
            },
            "datasets_used": [meta_ann, meta_mon],
            "key_stats": [
                {"label": "Annual Mean", "value": f"{var['mean']:.0f} mm", "detail": CITY_LABELS[city1]},
                {"label": "Variability (CV)", "value": f"{var['cv_percent']}%", "detail": f"SD ±{var['std_dev']:.0f} mm"},
                {"label": "Wettest Year", "value": f"{st['max_value']:.0f} mm", "detail": st["max_date"]},
                {"label": "Driest Year", "value": f"{st['min_value']:.0f} mm", "detail": st["min_date"]},
            ],
            "chart": chart,
            "secondary_chart": sec_chart,
            "follow_up_questions": [
                "Does rainfall vary between Mumbai and Jaipur?",
                "What about rainfall in Cherrapunji vs Leh?",
                "How does humidity differ between coastal and inland cities?",
            ],
            "suggested_investigations": SUGGESTED_INVESTIGATIONS[6:10],
            "glossary": [
                {"term": "Coefficient of Variation (CV)", "definition": "(Standard Deviation ÷ Mean) × 100 — measures relative rainfall reliability across years."},
                {"term": "Orographic Lift", "definition": "Moist air forced up mountains cools and condenses into heavy rainfall (e.g., Western Ghats, Khasi Hills)."},
            ],
        }
        base = _apply_ai_override(base, {"question": question, "topic": topic, "city": CITY_LABELS[city1], "stats": st, "variability": var})
        base["pipeline"] = _pipeline_steps(base["topic_label"], base["variables_required"], [meta_ann["title"]], st["sample_size"], chart["title"], base["explanation_engine_label"])
        return base

    # ------------------------------------------------------------------
    # 7. SEA LEVEL
    # ------------------------------------------------------------------
    if topic == "sea_level_trend":
        meta = store.get_metadata("sea_level_global")
        assert meta is not None
        df = store.get_dataframe("sea_level_global", year_start=start_year)
        res = compute_series_stats(df)
        st = res["stats"]
        rate_mm_yr = st["slope_per_year"] or 0.0

        # Check acceleration: first half vs second half slope
        mid_year = int(df["year"].median())
        s_early = compute_series_stats(df[df["year"] <= mid_year])["stats"]["slope_per_year"]
        s_late = compute_series_stats(df[df["year"] >= mid_year])["stats"]["slope_per_year"]

        chart = {
            "title": "Global Mean Sea Level Anomaly — Satellite Altimetry (NOAA LSA)",
            "subtitle": f"TOPEX/Poseidon, Jason-1/2/3 & Sentinel-6 | Rate: {rate_mm_yr:+.2f} mm/year",
            "chart_kind": "line",
            "x_title": "Year",
            "y_title": "Sea Level Anomaly (mm)",
            "units": "mm",
            "traces": [
                {"name": "Satellite Sea Level (mm)", "type": "scatter", "mode": "lines", "x": df["decimal_year"].tolist(), "y": df["value"].round(2).tolist(), "color": "#38bdf8", "fill": "tozeroy"},
                {"name": f"Linear Trend ({rate_mm_yr:+.2f} mm/yr)", "type": "scatter", "mode": "lines", "x": df["decimal_year"].tolist(), "y": [p["y"] for p in res["trendline"]], "color": "#f97316", "dash": "dash"},
            ],
            "annotation": f"Total change: {st['change_total']:+.1f} mm ({st['change_total']/10:+.1f} cm)",
        }

        base = {
            "investigation_id": inv_id,
            "question": question,
            "supported": True,
            "topic": topic,
            "topic_label": "Global Mean Sea Level Rise (Satellite Altimetry)",
            "variables_required": ["Global Mean Sea Level anomaly (mm)", "Linear rate (mm/year)", "Early vs recent half rate comparison"],
            "summary_answer": (
                f"Global mean sea level rose by roughly **{st['change_total']:+.1f} mm ({st['change_total']/10:+.1f} cm)** "
                f"from {st['start_date']} to {st['end_date']}, at an average linear rate of **{rate_mm_yr:+.2f} mm/year** "
                f"(early half: {s_early:+.2f} mm/yr vs recent half: {s_late:+.2f} mm/yr)."
            ),
            "student_explanation": (
                "Radar satellites bounce microwave pulses off the ocean surface and time the echo (*distance = c × t / 2*)! "
                "Two main Class 11 Physics mechanisms drive this rise: **(1) Thermal expansion** — warmer seawater expands (`ΔV = V₀γΔT`) — "
                "and **(2) Added water mass** from melting *land-based* glaciers and ice sheets (Greenland & Antarctica). "
                "Bonus Archimedes' Principle check: melting *floating* sea ice does NOT directly raise sea level!"
            ),
            "evidence": {
                "observed_facts": [
                    f"Average rate across {st['sample_size']} satellite observations: {rate_mm_yr:+.2f} mm/year (R² = {st['r_squared']:.3f}).",
                    f"Early period (≤{mid_year}) slope: {s_early:+.2f} mm/yr; Recent period (≥{mid_year}) slope: {s_late:+.2f} mm/yr.",
                    f"Net shift from {st['start_value']:+.1f} mm ({st['start_date']}) to {st['end_value']:+.1f} mm ({st['end_date']}).",
                ],
                "possible_interpretations": [
                    "A steeper slope in the recent half suggests acceleration, consistent with rising ocean heat content and accelerating ice-sheet melt.",
                ],
                "hypotheses": [
                    "Continued warming will keep elevating baseline coastal sea levels, amplifying cyclone storm surges in cities like Mumbai and Kolkata.",
                ],
                "cannot_be_established": [
                    "Global mean sea level does NOT tell you the exact rise at one specific harbour (local land sinking, ocean currents, and gravity effects shift regional sea level).",
                    "Satellite altimetry began in 1992–1993 and covers open oceans (±66° latitude) rather than polar ice-covered seas.",
                ],
            },
            "datasets_used": [meta],
            "key_stats": [
                {"label": "Average Rate", "value": f"{rate_mm_yr:+.2f} mm/yr", "detail": f"R² = {st['r_squared']:.3f}"},
                {"label": "Early vs Recent", "value": f"{s_early:+.2f} → {s_late:+.2f}", "detail": f"mm/yr split at {mid_year}"},
                {"label": "Cumulative Rise", "value": f"{st['change_total']:+.1f} mm", "detail": f"≈ {st['change_total']/10:+.1f} cm"},
                {"label": "Observations", "value": f"{st['sample_size']:,}", "detail": "Radar altimetry cycles"},
            ],
            "chart": chart,
            "secondary_chart": None,
            "follow_up_questions": [
                "How is ocean heat content changing?",
                "How is Arctic sea ice changing?",
                "Is Earth's temperature increasing?",
            ],
            "suggested_investigations": SUGGESTED_INVESTIGATIONS[:4],
            "glossary": [
                {"term": "Thermal Expansion", "definition": "Expansion of ocean water volume as it absorbs heat (ΔV = V₀γΔT)."},
                {"term": "Radar Altimetry", "definition": "Measuring sea-surface height from space using reflected microwave timing (d = c·t/2)."},
            ],
        }
        base = _apply_ai_override(base, {"question": question, "topic": topic, "stats": st, "rate_early_mm_yr": s_early, "rate_late_mm_yr": s_late})
        base["pipeline"] = _pipeline_steps(base["topic_label"], base["variables_required"], [meta["title"]], st["sample_size"], chart["title"], base["explanation_engine_label"])
        return base

    # ------------------------------------------------------------------
    # 8. AIR QUALITY INDEX (AQI) — COPERNICUS CAMS
    # ------------------------------------------------------------------
    if topic == "aqi_analysis":
        meta = store.get_metadata("aqi_india_daily")
        assert meta is not None
        valid_aqi_cities = ("delhi", "mumbai", "bengaluru", "chennai", "kolkata")
        c1 = next((c for c in cities_found if c in valid_aqi_cities), "delhi")
        c2 = next((c for c in cities_found if c in valid_aqi_cities and c != c1), "bengaluru" if c1 != "bengaluru" else "mumbai")

        df1 = store.get_dataframe("aqi_india_daily", city=c1)
        df2 = store.get_dataframe("aqi_india_daily", city=c2)
        m1, m2 = float(df1["value"].mean()), float(df2["value"].mean())
        pm1, pm2 = float(df1["secondary_value"].mean()), float(df2["secondary_value"].mean())

        chart = {
            "title": f"US Air Quality Index (Index, 0–500): {CITY_LABELS[c1]} vs {CITY_LABELS[c2]}",
            "subtitle": "IMPORTANT: US AQI is a DIMENSIONLESS INDEX — NOT a direct concentration (µg/m³)!",
            "chart_kind": "line",
            "x_title": "Date",
            "y_title": "US AQI (Dimensionless Index)",
            "units": "US AQI (index)",
            "traces": [
                {"name": f"{CITY_LABELS[c1]} (Avg AQI {m1:.0f})", "type": "scatter", "mode": "lines+markers", "x": df1["date"].tolist(), "y": df1["value"].round(1).tolist(), "color": "#fb7185"},
                {"name": f"{CITY_LABELS[c2]} (Avg AQI {m2:.0f})", "type": "scatter", "mode": "lines+markers", "x": df2["date"].tolist(), "y": df2["value"].round(1).tolist(), "color": "#22d3ee"},
            ],
            "annotation": f"Peak {CITY_LABELS[c1]}: {df1['value'].max():.0f} | Peak {CITY_LABELS[c2]}: {df2['value'].max():.0f}",
        }
        sec_chart = {
            "title": f"Actual PM2.5 Concentration (µg/m³): {CITY_LABELS[c1]} vs {CITY_LABELS[c2]}",
            "subtitle": "Mass concentration of fine inhalable particles ≤ 2.5 µm (direct physical unit: µg/m³)",
            "chart_kind": "line",
            "x_title": "Date",
            "y_title": "PM2.5 Concentration (µg/m³)",
            "units": "µg/m³",
            "traces": [
                {"name": f"{CITY_LABELS[c1]} PM2.5 (Avg {pm1:.1f} µg/m³)", "type": "scatter", "mode": "lines", "x": df1["date"].tolist(), "y": df1["secondary_value"].round(1).tolist(), "color": "#f97316"},
                {"name": f"{CITY_LABELS[c2]} PM2.5 (Avg {pm2:.1f} µg/m³)", "type": "scatter", "mode": "lines", "x": df2["date"].tolist(), "y": df2["secondary_value"].round(1).tolist(), "color": "#38bdf8"},
            ],
        }

        base = {
            "investigation_id": inv_id,
            "question": question,
            "supported": True,
            "topic": topic,
            "topic_label": f"Air Quality Index (AQI) & PM2.5: {CITY_LABELS[c1]} vs {CITY_LABELS[c2]}",
            "variables_required": ["US AQI (dimensionless 0–500 health index)", "PM2.5 mass concentration (µg/m³)", "Geographic comparison"],
            "summary_answer": (
                f"Over the cached 60-day Copernicus CAMS snapshot ({df1['date'].iloc[0]} to {df1['date'].iloc[-1]}), "
                f"**{CITY_LABELS[c1]}** averaged **US AQI {m1:.0f}** (PM2.5: {pm1:.1f} µg/m³), compared with "
                f"**{CITY_LABELS[c2]}** at **US AQI {m2:.0f}** (PM2.5: {pm2:.1f} µg/m³). "
                "Remember: AQI is a dimensionless *index*, not a direct pollutant concentration!"
            ),
            "student_explanation": (
                "Notice we plotted **two separate charts** to avoid a classic student mistake: "
                "the first shows **US AQI (no units — a 0–500 health-risk index)**, and the second shows actual **PM2.5 concentration (µg/m³)**. "
                "EPA maps raw pollutant concentrations onto the AQI scale using piecewise category breakpoints so citizens don't need to memorize different units for PM2.5, O₃, and NO₂. "
                "Geography plays a huge role too: wind dispersion, elevation (plateau vs enclosed plain), and coastal sea breezes strongly change how quickly fine aerosols clear out."
            ),
            "evidence": {
                "observed_facts": [
                    f"{CITY_LABELS[c1]}: mean US AQI = {m1:.1f} (max {df1['value'].max():.0f}); mean PM2.5 = {pm1:.1f} µg/m³.",
                    f"{CITY_LABELS[c2]}: mean US AQI = {m2:.1f} (max {df2['value'].max():.0f}); mean PM2.5 = {pm2:.1f} µg/m³.",
                    f"Data window: {df1['date'].iloc[0]} to {df1['date'].iloc[-1]} ({len(df1)} daily mean records per city from Copernicus CAMS).",
                ],
                "possible_interpretations": [
                    "Differences between the two cities reflect combined effects of emission density, meteorology (wind, boundary-layer height), and topography.",
                ],
                "hypotheses": [
                    "Winter temperature inversions and calm winds may trap particulate matter near ground level in northern inland basins.",
                ],
                "cannot_be_established": [
                    "A 60-day snapshot cannot establish multi-year air-quality trends or policy impacts.",
                    "Gridded atmospheric model output (~40 km cell) cannot capture hyper-local traffic-junction spikes measured by roadside CPCB monitors.",
                    "US AQI breakpoints differ slightly from India's CPCB National AQI scale.",
                ],
            },
            "datasets_used": [meta],
            "key_stats": [
                {"label": f"{CITY_LABELS[c1]} Avg AQI", "value": f"{m1:.0f}", "detail": "Dimensionless index"},
                {"label": f"{CITY_LABELS[c1]} PM2.5", "value": f"{pm1:.1f} µg/m³", "detail": "Direct concentration"},
                {"label": f"{CITY_LABELS[c2]} Avg AQI", "value": f"{m2:.0f}", "detail": "Dimensionless index"},
                {"label": f"{CITY_LABELS[c2]} PM2.5", "value": f"{pm2:.1f} µg/m³", "detail": "Direct concentration"},
            ],
            "chart": chart,
            "secondary_chart": sec_chart,
            "follow_up_questions": [
                "Compare air quality in Mumbai vs Kolkata",
                "Compare air quality in Delhi vs Chennai",
                "Does rainfall vary between different years?",
            ],
            "suggested_investigations": SUGGESTED_INVESTIGATIONS[:4],
            "glossary": [
                {"term": "US AQI (Index)", "definition": "Dimensionless 0–500 health-risk score computed from underlying pollutant concentrations."},
                {"term": "PM2.5", "definition": "Airborne particles ≤ 2.5 µm in diameter, measured directly in µg/m³."},
            ],
        }
        base = _apply_ai_override(base, {"question": question, "topic": topic, "city1": CITY_LABELS[c1], "city2": CITY_LABELS[c2], "aqi_means": [round(m1, 1), round(m2, 1)], "pm25_means_ug_m3": [round(pm1, 1), round(pm2, 1)]})
        base["pipeline"] = _pipeline_steps(base["topic_label"], base["variables_required"], [meta["title"]], len(df1) + len(df2), chart["title"], base["explanation_engine_label"])
        return base

    # ------------------------------------------------------------------
    # 9. HUMIDITY COMPARISON (RH% vs SPECIFIC HUMIDITY g/kg)
    # ------------------------------------------------------------------
    if topic == "humidity_comparison":
        meta = store.get_metadata("humidity_india_monthly")
        assert meta is not None
        valid_h = ("mumbai", "delhi", "bengaluru", "chennai", "cherrapunji", "jaipur", "leh")
        selected = [c for c in cities_found if c in valid_h][:3]
        if not selected:
            selected = ["mumbai", "delhi", "leh"]
        elif len(selected) == 1:
            selected.append("leh" if selected[0] != "leh" else "mumbai")

        m_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
        palette = ["#22d3ee", "#f59e0b", "#a78bfa"]
        rh_traces, qv_traces, kstats, fact_lines = [], [], [], []

        for idx, c in enumerate(selected):
            dfc = store.get_dataframe("humidity_india_monthly", city=c)
            rh_mean = dfc.groupby("month")["value"].mean().reindex(range(1, 13)).round(1).tolist()
            qv_mean = dfc.groupby("month")["secondary_value"].mean().reindex(range(1, 13)).round(2).tolist()
            rh_traces.append({"name": f"{CITY_LABELS[c]} RH (%)", "type": "scatter", "mode": "lines+markers", "x": m_names, "y": rh_mean, "color": palette[idx % len(palette)]})
            qv_traces.append({"name": f"{CITY_LABELS[c]} Specific (g/kg)", "type": "scatter", "mode": "lines+markers", "x": m_names, "y": qv_mean, "color": palette[idx % len(palette)]})
            overall_rh = float(dfc["value"].mean())
            overall_qv = float(dfc["secondary_value"].mean())
            kstats.append({"label": CITY_LABELS[c], "value": f"{overall_rh:.0f}% RH", "detail": f"{overall_qv:.1f} g/kg moisture"})
            fact_lines.append(f"{CITY_LABELS[c]}: annual mean Relative Humidity = {overall_rh:.1f}%, Specific Humidity = {overall_qv:.2f} g/kg.")

        chart = {
            "title": "Relative Humidity (%) Across Indian Climate Zones",
            "subtitle": "25-year monthly mean (NASA POWER, 2001–2025) — percentage of saturation at local temperature",
            "chart_kind": "line",
            "x_title": "Month",
            "y_title": "Relative Humidity (%)",
            "units": "% (RH)",
            "traces": rh_traces,
        }
        sec_chart = {
            "title": "Specific Humidity (g/kg) — Actual Moisture Mass in Air",
            "subtitle": "Watch how cold high-altitude Leh has VERY LOW water mass even when RH% rises!",
            "chart_kind": "line",
            "x_title": "Month",
            "y_title": "Specific Humidity (g/kg)",
            "units": "g/kg",
            "traces": qv_traces,
        }

        base = {
            "investigation_id": inv_id,
            "question": question,
            "supported": True,
            "topic": topic,
            "topic_label": "Humidity: Coastal vs Inland vs High-Altitude",
            "variables_required": ["Relative Humidity RH2M (%)", "Specific Humidity QV2M (g/kg)", "Monthly seasonal climatology"],
            "summary_answer": (
                "Coastal cities like **Mumbai** hold high moisture year-round (high both in % RH and g/kg), "
                "inland **New Delhi** swings dramatically between dry pre-monsoon heat and humid monsoon months, "
                "and cold **Leh** reveals a key physics paradox: moderate/high RH% with very tiny actual water vapour (g/kg)."
            ),
            "student_explanation": (
                "Why show both charts? Because **Relative Humidity (%)** depends strongly on *temperature* (warm air can hold exponentially more water vapour before condensing). "
                "Comparing **Specific Humidity (g/kg)** removes temperature's disguise and shows the real mass of water vapour in 1 kg of moist air — straight from Class 11 Physics (saturation vapour pressure) and Geography!"
            ),
            "evidence": {
                "observed_facts": fact_lines,
                "possible_interpretations": [
                    "Proximity to warm Arabian Sea / Bay of Bengal air masses keeps coastal Specific Humidity elevated even outside peak monsoon months.",
                ],
                "hypotheses": [
                    "Rising temperatures under global warming increase saturation vapour pressure (~7% per °C, Clausius–Clapeyron), allowing air to hold more moisture.",
                ],
                "cannot_be_established": [
                    "Monthly 50 km reanalysis averages do not represent street-level heat index or indoor humidity comfort.",
                ],
            },
            "datasets_used": [meta],
            "key_stats": kstats[:4],
            "chart": chart,
            "secondary_chart": sec_chart,
            "follow_up_questions": [
                "How does humidity compare between Chennai and Jaipur?",
                "Does rainfall vary between different years?",
                "Is Earth's temperature increasing?",
            ],
            "suggested_investigations": SUGGESTED_INVESTIGATIONS[:4],
            "glossary": [
                {"term": "Relative Humidity (%)", "definition": "Ratio of actual vapour pressure to saturation vapour pressure at that temperature × 100."},
                {"term": "Specific Humidity (g/kg)", "definition": "Actual grams of water vapour per kilogram of moist air."},
            ],
        }
        base = _apply_ai_override(base, {"question": question, "topic": topic, "city_summary": fact_lines})
        base["pipeline"] = _pipeline_steps(base["topic_label"], base["variables_required"], [meta["title"]], len(selected) * 300, chart["title"], base["explanation_engine_label"])
        return base

    # ------------------------------------------------------------------
    # 10. OTHER DATASETS: METHANE/N2O, ARCTIC SEA ICE, OCEAN HEAT CONTENT
    # ------------------------------------------------------------------
    if topic == "methane_and_ghg":
        ds_id = "n2o_global_monthly" if ("nitrous" in q_lower or "n2o" in q_lower or "n₂o" in q_lower) else "ch4_global_monthly"
        meta = store.get_metadata(ds_id)
        assert meta is not None
        df = store.get_dataframe(ds_id, year_start=start_year)
        res = compute_series_stats(df)
        st = res["stats"]
        gas = "Nitrous Oxide (N₂O)" if "n2o" in ds_id else "Methane (CH₄)"
        chart = {
            "title": f"Global Atmospheric {gas} — Monthly Mean (NOAA GML)",
            "subtitle": f"Units: ppb (parts per billion) | Trend: {st['slope_per_decade']:+.1f} ppb/decade",
            "chart_kind": "line",
            "x_title": "Month",
            "y_title": f"{gas} Concentration (ppb)",
            "units": "ppb",
            "traces": [
                {"name": f"Monthly Mean {gas}", "type": "scatter", "mode": "lines", "x": df["date"].tolist(), "y": df["value"].round(1).tolist(), "color": "#a78bfa"},
                {"name": "Deseasonalized Trend", "type": "scatter", "mode": "lines", "x": df["date"].tolist(), "y": df["secondary_value"].round(1).tolist(), "color": "#f59e0b", "dash": "dash"},
            ],
        }
        base = {
            "investigation_id": inv_id,
            "question": question,
            "supported": True,
            "topic": topic,
            "topic_label": f"Global Greenhouse Gas: {gas}",
            "variables_required": [f"Monthly dry-air {gas} mole fraction (ppb)", "Linear growth rate (ppb/decade)"],
            "summary_answer": f"Global {gas} rose from **{st['start_value']:.1f} ppb ({st['start_date']})** to **{st['end_value']:.1f} ppb ({st['end_date']})**, a total change of **{st['change_total']:+.1f} ppb** ({st['slope_per_decade']:+.1f} ppb/decade).",
            "student_explanation": f"Remember unit scaling: **1 ppm = 1,000 ppb**. Even though {gas} is measured in parts per billion (far less abundant than CO₂), each molecule absorbs thermal infrared radiation far more strongly than a CO₂ molecule — amplifying global radiative forcing.",
            "evidence": {
                "observed_facts": [f"Start: {st['start_value']:.1f} ppb ({st['start_date']}); End: {st['end_value']:.1f} ppb ({st['end_date']}).", f"Linear trend: {st['slope_per_decade']:+.1f} ppb/decade (R² = {st['r_squared']:.3f})."],
                "possible_interpretations": ["Sustained upward trends add radiative forcing alongside CO₂."],
                "hypotheses": ["Changes in wetlands, agriculture, fossil-fuel extraction, and OH radical chemistry may drive short-term shifts in growth rate."],
                "cannot_be_established": ["Global background records alone cannot pinpoint exact country-by-country emission sources."],
            },
            "datasets_used": [meta],
            "key_stats": [
                {"label": "Latest Value", "value": f"{st['end_value']:.1f} ppb", "detail": st["end_date"]},
                {"label": "Net Change", "value": f"{st['change_total']:+.1f} ppb", "detail": f"+{st['change_percent']:.1f}%"},
                {"label": "Rate", "value": f"{st['slope_per_decade']:+.1f} ppb/dec", "detail": f"R² = {st['r_squared']:.3f}"},
                {"label": "Observations", "value": f"{st['sample_size']}", "detail": "Monthly means"},
            ],
            "chart": chart,
            "secondary_chart": None,
            "follow_up_questions": ["How has atmospheric CO2 changed?", "Is there a relationship between temperature and CO2?", "How is ocean heat content changing?"],
            "suggested_investigations": SUGGESTED_INVESTIGATIONS[:4],
            "glossary": [{"term": "ppb", "definition": "Parts per billion (1 ppm = 1,000 ppb)."}],
        }
        base = _apply_ai_override(base, {"question": question, "topic": topic, "gas": gas, "stats": st})
        base["pipeline"] = _pipeline_steps(base["topic_label"], base["variables_required"], [meta["title"]], st["sample_size"], chart["title"], base["explanation_engine_label"])
        return base

    if topic == "arctic_sea_ice":
        meta = store.get_metadata("arctic_sea_ice_sep")
        assert meta is not None
        df = store.get_dataframe("arctic_sea_ice_sep", year_start=start_year)
        res = compute_series_stats(df)
        st = res["stats"]
        chart = {
            "title": "Arctic Sea Ice Extent — September Minimum (NSIDC)",
            "subtitle": f"Passive-microwave satellite record | Trend: {st['slope_per_decade']:+.2f} million km²/decade",
            "chart_kind": "line",
            "x_title": "Year",
            "y_title": "Sea Ice Extent (million km²)",
            "units": "million km²",
            "traces": [
                {"name": "September Sea Ice Extent", "type": "scatter", "mode": "lines+markers", "x": df["year"].tolist(), "y": df["value"].round(2).tolist(), "color": "#67e8f9", "fill": "tozeroy"},
                {"name": f"Linear Trend ({st['slope_per_decade']:+.2f} M km²/dec)", "type": "scatter", "mode": "lines", "x": df["year"].tolist(), "y": [p["y"] for p in res["trendline"]], "color": "#f43f5e", "dash": "dash"},
            ],
            "annotation": f"Record low: {st['min_value']:.2f} M km² ({st['min_date']})",
        }
        base = {
            "investigation_id": inv_id,
            "question": question,
            "supported": True,
            "topic": topic,
            "topic_label": "Arctic Sea Ice Extent Decline",
            "variables_required": ["September minimum sea-ice extent (million km²)", "Linear rate of decline"],
            "summary_answer": f"Yes — Arctic September minimum sea-ice extent declined at **{st['slope_per_decade']:+.2f} million km²/decade** ({st['start_date']}–{st['end_date']}), with the lowest minimum at **{st['min_value']:.2f} million km² in {st['min_date']}**.",
            "student_explanation": f"For scale, **India's entire land area is ~3.29 million km²**. Losing ~{abs(st['change_total']):.1f} million km² of late-summer Arctic ice is like replacing bright mirrors (high *albedo* ~0.7) with dark ocean water (low *albedo* ~0.06), creating the **ice-albedo feedback** loop!",
            "evidence": {
                "observed_facts": [f"Linear trend ({st['start_date']}–{st['end_date']}): {st['slope_per_decade']:+.3f} million km²/decade (R² = {st['r_squared']:.3f}).", f"Maximum: {st['max_value']:.2f} M km² ({st['max_date']}); Minimum: {st['min_value']:.2f} M km² ({st['min_date']})."],
                "possible_interpretations": ["Declining summer ice shrinks Earth's reflective polar cap and warms the Arctic faster than the global average."],
                "hypotheses": ["Loss of multi-year thick ice may make remaining sea ice even more sensitive to warm summer storms."],
                "cannot_be_established": ["Extent measures horizontal area (≥15% ice), NOT ice thickness or total volume.", "Melting floating sea ice does not directly raise sea level (Archimedes' principle)."],
            },
            "datasets_used": [meta],
            "key_stats": [
                {"label": "Decline Rate", "value": f"{st['slope_per_decade']:+.2f} M km²/dec", "detail": f"R² = {st['r_squared']:.3f}"},
                {"label": "Record Minimum", "value": f"{st['min_value']:.2f} M km²", "detail": f"Year {st['min_date']}"},
                {"label": "Net Change", "value": f"{st['change_total']:+.2f} M km²", "detail": f"{st['start_date']}→{st['end_date']}"},
                {"label": "Years Observed", "value": str(st["sample_size"]), "detail": "NSIDC satellites"},
            ],
            "chart": chart,
            "secondary_chart": None,
            "follow_up_questions": ["Is Earth's temperature increasing?", "How is sea level changing?", "How is ocean heat content changing?"],
            "suggested_investigations": SUGGESTED_INVESTIGATIONS[:4],
            "glossary": [{"term": "Albedo", "definition": "Fraction of incoming solar radiation reflected by a surface."}],
        }
        base = _apply_ai_override(base, {"question": question, "topic": topic, "stats": st})
        base["pipeline"] = _pipeline_steps(base["topic_label"], base["variables_required"], [meta["title"]], st["sample_size"], chart["title"], base["explanation_engine_label"])
        return base

    # ocean_heat_content
    meta = store.get_metadata("ocean_heat_content_global")
    assert meta is not None
    df = store.get_dataframe("ocean_heat_content_global", year_start=start_year)
    res = compute_series_stats(df)
    st = res["stats"]
    chart = {
        "title": "Global Ocean Heat Content Anomaly (0–2000 m Depth)",
        "subtitle": f"NOAA World Ocean Atlas | Units: 10²² Joules (10 Zettajoules)",
        "chart_kind": "area",
        "x_title": "Year (Pentad Center)",
        "y_title": "Ocean Heat Anomaly (10²² J)",
        "units": "10²² J",
        "traces": [
            {"name": "Ocean Heat Content (0–2000 m)", "type": "scatter", "mode": "lines+markers", "x": df["year"].tolist(), "y": df["value"].round(2).tolist(), "color": "#06b6d4", "fill": "tozeroy"},
            {"name": f"Linear Trend ({st['slope_per_decade']:+.2f} ×10²² J/dec)", "type": "scatter", "mode": "lines", "x": df["year"].tolist(), "y": [p["y"] for p in res["trendline"]], "color": "#f97316", "dash": "dash"},
        ],
    }
    base = {
        "investigation_id": inv_id,
        "question": question,
        "supported": True,
        "topic": topic,
        "topic_label": "Global Ocean Heat Content (0–2000 m)",
        "variables_required": ["Ocean heat content anomaly (10²² J)", "Pentadal linear trend"],
        "summary_answer": f"Earth's upper 2,000 m of ocean absorbed an extra **{st['change_total']:+.2f} × 10²² J** between {st['start_date']} and {st['end_date']} (linear trend: **{st['slope_per_decade']:+.2f} × 10²² J/decade**).",
        "student_explanation": "Because water has a huge specific heat capacity (`c ≈ 4,186 J kg⁻¹ K⁻¹`), **over 90% of global warming's excess heat ends up inside the oceans** — not the air! Remember `Q = m·c·ΔT` from Class 11 Physics: this massive energy uptake powers thermal-expansion sea-level rise and fuels stronger tropical cyclones.",
        "evidence": {
            "observed_facts": [f"Pentadal trend ({st['start_date']}–{st['end_date']}): {st['slope_per_decade']:+.2f} × 10²² J/decade (R² = {st['r_squared']:.3f}).", f"Maximum anomaly: {st['max_value']:+.2f} × 10²² J ({st['max_date']})."],
            "possible_interpretations": ["Continuous heat uptake by the ocean shows a persistent planetary energy imbalance."],
            "hypotheses": ["Extra upper-ocean warmth intensifies marine heatwaves and accelerates coastal storm energy."],
            "cannot_be_established": ["This dataset covers only 0–2,000 m depth; deeper abyssal ocean layers have sparser coverage.", "Earlier pre-2004 measurements before Argo robotic floats carry wider uncertainty."],
        },
        "datasets_used": [meta],
        "key_stats": [
            {"label": "Peak Heat Anomaly", "value": f"{st['max_value']:+.1f} ×10²² J", "detail": f"Year {st['max_date']}"},
            {"label": "Warming Rate", "value": f"{st['slope_per_decade']:+.2f} /dec", "detail": "×10²² Joules"},
            {"label": "Net Change", "value": f"{st['change_total']:+.1f} ×10²² J", "detail": f"{st['start_date']}→{st['end_date']}"},
            {"label": "Fit Quality", "value": f"R² = {st['r_squared']:.3f}", "detail": f"{st['sample_size']} pentads"},
        ],
        "chart": chart,
        "secondary_chart": None,
        "follow_up_questions": ["How is sea level changing?", "Is Earth's temperature increasing?", "Is there a relationship between temperature and CO2?"],
        "suggested_investigations": SUGGESTED_INVESTIGATIONS[:4],
        "glossary": [{"term": "Zettajoule (ZJ)", "definition": "10²¹ Joules — unit used for planetary-scale ocean heat storage."}],
    }
    base = _apply_ai_override(base, {"question": question, "topic": topic, "stats": st})
    base["pipeline"] = _pipeline_steps(base["topic_label"], base["variables_required"], [meta["title"]], st["sample_size"], chart["title"], base["explanation_engine_label"])
    return base
