"""Class 11–12 (NCERT-aligned) scientific explanations, glossary, and follow-ups."""
from __future__ import annotations

from typing import Any


CATEGORY_DEFINITIONS: list[dict[str, str]] = [
    {
        "id": "temperature",
        "title": "Global Temperature",
        "short_title": "Temperature",
        "tagline": "Track Earth's surface warming since 1850 using temperature anomalies.",
        "description": "Compare combined land-and-ocean, land-only, and ocean-only surface temperature anomalies from NOAA NCEI to see how Earth's thermal energy balance is shifting.",
        "primary_units": "°C anomaly",
    },
    {
        "id": "aqi",
        "title": "Air Quality Index (AQI)",
        "short_title": "Air Quality (AQI)",
        "tagline": "Understand the AQI index scale alongside real PM2.5 and PM10 concentrations.",
        "description": "Explore Copernicus CAMS atmospheric composition across 5 major Indian cities. Learn why AQI is a dimensionless index rather than a direct pollutant concentration.",
        "primary_units": "US AQI (index) | µg/m³",
    },
    {
        "id": "co2",
        "title": "Atmospheric CO₂",
        "short_title": "Atmospheric CO₂",
        "tagline": "Examine the iconic Keeling Curve and global carbon dioxide measurements.",
        "description": "Inspect direct atmospheric CO₂ measurements in parts per million (ppm) from NOAA's Mauna Loa Observatory and global marine monitoring network since 1958.",
        "primary_units": "ppm",
    },
    {
        "id": "rainfall",
        "title": "Rainfall & Monsoons",
        "short_title": "Rainfall",
        "tagline": "Investigate India's monsoon cycles, extremes, and year-to-year variability.",
        "description": "Analyze 25 years of NASA LaRC POWER precipitation records across 7 contrasting Indian climate zones — from Mumbai and Cherrapunji to Chennai, Jaipur, and Leh.",
        "primary_units": "mm/year | mm/month",
    },
    {
        "id": "humidity",
        "title": "Atmospheric Humidity",
        "short_title": "Humidity",
        "tagline": "Compare Relative Humidity (%) with actual moisture content (Specific Humidity, g/kg).",
        "description": "Discover how temperature controls saturation vapour pressure using NASA POWER observations across coastal, continental, plateau, and high-altitude Indian cities.",
        "primary_units": "% (RH) | g/kg",
    },
    {
        "id": "sea_level",
        "title": "Global Sea Level",
        "short_title": "Sea Level",
        "tagline": "Follow radar satellite measurements of rising global oceans since 1993.",
        "description": "Investigate multi-mission satellite altimetry (TOPEX/Poseidon, Jason-1/2/3, Sentinel-6) from NOAA LSA and connect sea-level rise to thermal expansion and land-ice melt.",
        "primary_units": "mm",
    },
    {
        "id": "solar",
        "title": "Solar Activity",
        "short_title": "Solar Activity",
        "tagline": "Explore over 300 years of sunspot records and the ~11-year solar cycle.",
        "description": "Analyze WDC-SILSO International Sunspot Numbers dating back to 1700 to observe solar maxima, minima, and test whether solar cycles explain modern warming.",
        "primary_units": "sunspot number",
    },
    {
        "id": "other",
        "title": "Other Scientific Data",
        "short_title": "Other Datasets",
        "tagline": "Dive deeper into methane, nitrous oxide, Arctic sea ice, and ocean heat.",
        "description": "Extend your investigation with NOAA GML greenhouse gases (CH₄, N₂O in ppb), NSIDC Arctic September sea-ice extent (million km²), and NOAA Global Ocean Heat Content.",
        "primary_units": "ppb | million km² | 10²² J",
    },
]


def build_education_guide(meta: dict[str, Any], stats: dict[str, Any]) -> dict[str, Any]:
    """Generate a Class 12 student-friendly 7-part scientific guide grounded in real stats."""
    cat = meta["category"]
    ds_id = meta["id"]
    units = meta["units"]
    slope_dec = stats.get("slope_per_decade")
    start_d = stats["start_date"]
    end_d = stats["end_date"]
    start_v = stats["start_value"]
    end_v = stats["end_value"]
    min_v, min_d = stats["min_value"], stats["min_date"]
    max_v, max_d = stats["max_value"], stats["max_date"]
    mean_v = stats["mean_value"]

    slope_str = f"{slope_dec:+.3f} {units}/decade" if slope_dec is not None else "calculated across the plotted window"

    if cat == "temperature":
        surface_note = ""
        if "land_annual" in ds_id:
            surface_note = "Because soil and rock have a much lower specific heat capacity than water, land warms noticeably faster than the global average."
        elif "ocean_annual" in ds_id:
            surface_note = "Water has a very high specific heat capacity (≈ 4,186 J kg⁻¹ K⁻¹), so oceans absorb huge heat energy while warming more slowly than land."
        else:
            surface_note = "Combining land and ocean surfaces gives the most representative picture of Earth's overall surface energy balance."
        return {
            "what_is_measured": (
                f"This dataset measures Earth's surface temperature anomaly — how much warmer or cooler a period is "
                f"compared with NOAA's {meta.get('baseline_period', '1901–2000')} reference average. {surface_note}"
            ),
            "why_it_matters": (
                "Even a 1 °C rise in global average temperature represents an enormous amount of extra thermal energy "
                "stored across Earth's atmosphere, oceans, and land. Small global shifts intensify heatwaves, alter "
                "monsoon moisture patterns, melt glaciers, and raise sea levels through thermal expansion."
            ),
            "what_units_mean": (
                f"Values are in {units}. A value of +1.0 °C means the planet was 1.0 °C warmer than the baseline average, "
                "NOT that the temperature outside was 1 °C! Scientists use anomalies because they remain consistent across "
                "mountains, deserts, and oceans at different elevations."
            ),
            "how_to_read_graph": (
                "The horizontal (x) axis shows time, and the vertical (y) axis shows the temperature anomaly (°C). "
                "The 0.0 °C line marks the historical baseline. Points below zero are cooler than the baseline; "
                "points above zero are warmer. The dashed line is the linear least-squares best-fit trend."
            ),
            "observed_patterns": (
                f"From {start_d} ({start_v:+.2f} °C) to {end_d} ({end_v:+.2f} °C), the overall linear trend is {slope_str}. "
                f"The lowest reading in this view occurred in {min_d} ({min_v:+.2f} °C) and the highest in {max_d} ({max_v:+.2f} °C). "
                "Notice how short-term ups and downs (like El Niño/La Niña) sit on top of a much larger long-term upward climb after the 1970s."
            ),
            "supported_conclusions": (
                "The observational record clearly supports that Earth's global surface has warmed significantly since the late 19th century, "
                "with most of the warmest years occurring recently. However, this single graph alone shows *what* happened — to investigate "
                "*why* it happened, compare it with greenhouse gas (CO₂, CH₄) and solar activity records in EXPLORA."
            ),
            "data_limitations": " ".join(meta.get("limitations", [])),
            "ncert_connections": [
                "Class 11 Physics — Thermal Properties of Matter (Specific Heat Capacity & Land vs Ocean warming)",
                "Class 11 Physics — Radiation & Energy Balance (Blackbody radiation & Greenhouse effect)",
                "Class 11 Geography — Composition & Structure of Atmosphere / Solar Radiation & Heat Budget",
            ],
            "glossary": [
                {"term": "Temperature Anomaly", "definition": "Difference between an observed temperature and a long-term average baseline temperature (e.g., 1901–2000)."},
                {"term": "Specific Heat Capacity", "definition": "Heat required to raise the temperature of 1 kg of a substance by 1 K (water is ~4× higher than typical dry soil/rock)."},
                {"term": "El Niño / La Niña", "definition": "Natural Pacific Ocean warming/cooling cycles that temporarily nudge global average temperature up or down over 1–2 years."},
                {"term": "Linear Trend", "definition": "A straight best-fit line (y = mx + c) summarizing the average rate of change over the selected time span."},
            ],
            "follow_up_questions": [
                "Is Earth's temperature increasing?",
                "Is there a relationship between temperature and CO2?",
                "Can solar activity explain recent global warming?",
            ],
        }

    if cat == "aqi":
        return {
            "aqi_notice": (
                "CRITICAL DISTINCTION: AQI is a DIMENSIONLESS INDEX (a health-risk score from 0 to 500), "
                "NOT a direct pollutant concentration! Never write 'AQI in µg/m³' or 'AQI in ppm'. "
                "Actual measured/modelled pollutant concentrations (such as PM2.5 and PM10) are reported in µg/m³."
            ),
            "what_is_measured": (
                "Two different things are plotted together: (1) Daily mean US Air Quality Index (AQI), a simplified health-risk score "
                "from 0 (Good) to 500 (Hazardous), and (2) actual PM2.5 concentration (µg/m³) — fine inhalable particles smaller than "
                "2.5 micrometres in diameter (about 30× thinner than a human hair)."
            ),
            "why_it_matters": (
                "PM2.5 particles are tiny enough to pass deep into the alveoli of the lungs and enter the bloodstream, "
                "increasing respiratory and cardiovascular risks. Translating multiple gases and particles into one AQI "
                "number lets the public quickly judge daily air safety."
            ),
            "what_units_mean": (
                "US AQI has NO physical units — it is a piecewise-linear index mapped from pollutant concentrations using EPA breakpoints "
                "(0–50 Good, 51–100 Moderate, 101–150 Unhealthy for Sensitive Groups, 151–200 Unhealthy, 201–300 Very Unhealthy, 301+ Hazardous). "
                "Meanwhile, µg/m³ means micrograms (10⁻⁶ g) of particles per cubic metre of air."
            ),
            "how_to_read_graph": (
                "Compare the daily US AQI curve (left axis, index score) with the PM2.5 curve (right axis, µg/m³). "
                "When PM2.5 rises, US AQI jumps accordingly — though NOT in a straight proportional line, because AQI breakpoints change slope across categories."
            ),
            "observed_patterns": (
                f"Across this window ({start_d} to {end_d}), mean US AQI averaged {mean_v:.1f} (index), ranging from {min_v:.1f} ({min_d}) "
                f"to {max_v:.1f} ({max_d}). Switch between New Delhi, Mumbai, Bengaluru, Chennai, and Kolkata to compare coastal sea-breeze dispersion "
                "against inland Indo-Gangetic Plain trapping."
            ),
            "supported_conclusions": (
                "This dataset demonstrates clear short-term day-to-day air quality variation driven by weather (wind speed, boundary-layer height, rain washout) "
                "and emissions. It also illustrates how city geography strongly influences pollutant accumulation."
            ),
            "data_limitations": " ".join(meta.get("limitations", [])),
            "ncert_connections": [
                "Class 11 Chemistry — Environmental Chemistry (Particulate pollutants, Photochemical smog, NO₂ & O₃)",
                "Class 12 Biology — Human Health / Environmental Issues (Respiratory impact of fine aerosols)",
                "Class 11 Geography — Atmospheric Pressure & Winds (Temperature inversion & pollutant trapping)",
            ],
            "glossary": [
                {"term": "AQI (Air Quality Index)", "definition": "A dimensionless number (0–500) summarizing health risk from the worst-ranking air pollutant in a given period."},
                {"term": "PM2.5", "definition": "Suspended particulate matter (solid/liquid droplets) with aerodynamic diameter ≤ 2.5 micrometres, measured in µg/m³."},
                {"term": "Temperature Inversion", "definition": "An atmospheric condition where warm air traps cooler air near the ground, preventing smoke and dust from rising and dispersing."},
                {"term": "Reanalysis / Model Grid", "definition": "Physics-based atmospheric simulations combined with satellite and ground observations (here, Copernicus CAMS)."},
            ],
            "follow_up_questions": [
                "What is happening to air quality in Delhi vs Bengaluru?",
                "How does PM2.5 relate to the Air Quality Index?",
                "Does rainfall vary between different years?",
            ],
        }

    if cat == "co2":
        return {
            "what_is_measured": (
                "This dataset measures the dry-air mole fraction of carbon dioxide (CO₂) in Earth's atmosphere — "
                "the famous Keeling Curve started by Charles David Keeling at Mauna Loa Observatory in 1958 (or NOAA's global marine average)."
            ),
            "why_it_matters": (
                "CO₂ is the most important long-lived human-emitted greenhouse gas. Its asymmetric stretching and bending "
                "molecular vibrations absorb outgoing infrared (IR) radiation emitted by Earth's surface, trapping heat in the lower atmosphere."
            ),
            "what_units_mean": (
                "ppm stands for parts per million by volume/mole fraction. A reading of 425 ppm means that out of every "
                "1,000,000 dry air molecules (mostly N₂ and O₂), 425 are CO₂ molecules. Even though 0.0425% sounds tiny, "
                "CO₂ has an outsized effect because N₂ and O₂ cannot absorb infrared radiation effectively."
            ),
            "how_to_read_graph": (
                "On monthly plots, look at TWO features at once: (1) the sharp yearly sawtooth wave (seasonal cycle) and "
                "(2) the smooth upward baseline curve (long-term trend). Every spring/summer in the Northern Hemisphere, plants "
                "absorb CO₂ through photosynthesis (curve dips); in autumn/winter, decay and respiration release CO₂ (curve rises)."
            ),
            "observed_patterns": (
                f"Over {start_d} to {end_d}, CO₂ increased from {start_v:.2f} ppm to {end_v:.2f} ppm (a total rise of {end_v - start_v:+.2f} ppm). "
                f"The average linear growth rate over this span is {slope_str}. Look closely at the curve — it bends slightly upward, showing accelerating growth."
            ),
            "supported_conclusions": (
                "The observational data establishes beyond doubt that atmospheric CO₂ has risen steadily and rapidly over the last six decades, "
                "superimposed on a regular annual biological cycle. Combined with radiative physics and isotope measurements (not shown here), "
                "scientists attribute the long-term rise primarily to fossil-fuel combustion and land-use change."
            ),
            "data_limitations": " ".join(meta.get("limitations", [])),
            "ncert_connections": [
                "Class 11 Chemistry — Chemical Bonding & Molecular Structure (CO₂ vibrational modes & IR absorption)",
                "Class 11 Chemistry — Some Basic Concepts of Chemistry (Mole fraction & ppm concentration)",
                "Class 12 Biology — Ecosystem (Carbon cycle: Photosynthesis vs Cellular respiration)",
            ],
            "glossary": [
                {"term": "ppm (Parts Per Million)", "definition": "Number of CO₂ molecules per million dry air molecules (1 ppm = 0.0001% by mole fraction)."},
                {"term": "Keeling Curve", "definition": "Continuous record of atmospheric CO₂ at Mauna Loa Observatory, Hawaii, showing both seasonal waves and long-term rise."},
                {"term": "Deseasonalized Trend", "definition": "Data with the repeating annual photosynthesis/respiration cycle mathematically removed to reveal the underlying climb."},
                {"term": "Greenhouse Effect", "definition": "Process where polyatomic gases (CO₂, CH₄, H₂O) absorb outgoing thermal IR radiation and re-emit part of it back toward Earth's surface."},
            ],
            "follow_up_questions": [
                "How has atmospheric CO2 changed?",
                "Is there a relationship between temperature and CO2?",
                "How is methane changing compared with CO2?",
            ],
        }

    if cat == "rainfall":
        is_annual = "annual" in ds_id
        return {
            "what_is_measured": (
                f"NASA LaRC POWER {'annual total' if is_annual else 'monthly'} precipitation (PRECTOTCORR) — the depth of liquid water "
                "that would collect on flat ground from rain (or melted snow) over the specified period without runoff or evaporation."
            ),
            "why_it_matters": (
                "Rainfall drives India's agriculture (especially kharif crops), replenishes rivers and groundwater aquifers, "
                "powers hydroelectric dams, and triggers both droughts (deficit years) and urban flooding (extreme bursts)."
            ),
            "what_units_mean": (
                f"{units}: 1 millimetre (mm) of rainfall means 1 litre of water spread evenly over 1 square metre (10⁻³ m × 1 m² = 10⁻³ m³ = 1 L). "
                "So 1,000 mm of annual rainfall equals 1,000 litres per square metre!"
            ),
            "how_to_read_graph": (
                "Bar height shows how much rain fell in each year or month. Compare the tallest bars (flood/heavy monsoon years) "
                "with the shortest bars (deficit/drought years). Toggle to the Monthly view to spot the June–September Southwest Monsoon "
                "peak in Mumbai/Cherrapunji vs the October–December Northeast Monsoon peak in Chennai."
            ),
            "observed_patterns": (
                f"In this city selection ({start_d} to {end_d}), rainfall averaged {mean_v:.1f} {units.split('/')[0]}, "
                f"with a minimum of {min_v:.1f} ({min_d}) and a maximum of {max_v:.1f} ({max_d}). "
                f"The standard deviation is {stats['std_dev']:.1f}, demonstrating substantial natural variability."
            ),
            "supported_conclusions": (
                "The record clearly demonstrates strong inter-annual and seasonal rainfall variability across India's climate zones, "
                "plus dramatic geographic contrast (orographic rain in Cherrapunji vs rain-shadow/arid Leh and Jaipur). "
                "A 25-year window is often too short to declare a definitive local long-term trend given high year-to-year monsoon noise."
            ),
            "data_limitations": " ".join(meta.get("limitations", [])),
            "ncert_connections": [
                "Class 11 Geography — Climate (Indian Monsoon, Orographic rainfall, Western Ghats & Meghalaya Plateau)",
                "Class 11 Physics — Mechanical Properties of Fluids / Volume calculation (1 mm rain = 1 L/m²)",
                "Class 11 Mathematics — Statistics (Mean, Standard Deviation, Variability)",
            ],
            "glossary": [
                {"term": "Orographic Rainfall", "definition": "Rain caused when moist air is forced upward by mountains (like Western Ghats or Khasi Hills), cools adiabatically, and condenses."},
                {"term": "Southwest vs Northeast Monsoon", "definition": "Most of India gets rain from moist SW winds (June–Sept); Tamil Nadu/Chennai peaks during the retreating NE winds (Oct–Dec)."},
                {"term": "Standard Deviation", "definition": "Statistical measure of how spread out yearly rainfall totals are from the long-term average."},
                {"term": "Reanalysis Grid", "definition": "Gridded historical weather estimate (~50 km cell) fusing satellite data, balloons, and atmospheric physics equations."},
            ],
            "follow_up_questions": [
                "Does rainfall vary between different years?",
                "How does humidity differ between coastal and inland cities?",
                "Is Earth's temperature increasing?",
            ],
        }

    if cat == "humidity":
        return {
            "what_is_measured": (
                "Two complementary moisture measurements at 2 metres above ground from NASA POWER: "
                "(1) Relative Humidity (RH2M, %) and (2) Specific Humidity (QV2M, g/kg — actual mass of water vapour per kg of moist air)."
            ),
            "why_it_matters": (
                "Humidity controls human heat stress (sweat evaporates poorly in humid air), cloud formation, fog, rainfall potential, "
                "crop diseases, and Earth's natural greenhouse feedback (water vapour is Earth's most abundant greenhouse gas)."
            ),
            "what_units_mean": (
                "Relative Humidity (%) = (Actual vapour pressure / Saturation vapour pressure at that T) × 100. "
                "Crucially, saturation vapour pressure increases rapidly with temperature! So 50% RH in hot summer air holds FAR more water "
                "than 50% RH in freezing winter air. Specific Humidity (g/kg) solves that ambiguity by measuring actual water mass directly."
            ),
            "how_to_read_graph": (
                "Watch the cyan line (Relative Humidity, %) and compare it with the secondary amber/violet curve (Specific Humidity, g/kg) "
                "when plotted in dual mode. Notice how coastal Mumbai maintains high moisture year-round, while New Delhi drops sharply in dry April–May "
                "heat before surging in the July–September monsoon."
            ),
            "observed_patterns": (
                f"For the selected city ({start_d} to {end_d}), Relative Humidity averaged {mean_v:.1f}%, ranging from {min_v:.1f}% ({min_d}) "
                f"to {max_v:.1f}% ({max_d}). Try selecting Leh to see a cool high-altitude paradox where air feels bone-dry (tiny g/kg) "
                "even when Relative Humidity rises in winter!"
            ),
            "supported_conclusions": (
                "The dataset shows strong seasonal and geographic control over atmospheric water vapour driven by proximity to oceans, "
                "monsoon winds, altitude, and air temperature. Relative Humidity alone can mislead without checking temperature or Specific Humidity."
            ),
            "data_limitations": " ".join(meta.get("limitations", [])),
            "ncert_connections": [
                "Class 11 Physics — Kinetic Theory & Thermodynamics (Vapour pressure, Phase change & Latent heat)",
                "Class 11 Geography — Water in the Atmosphere (Relative vs Absolute/Specific Humidity, Dew Point)",
                "Class 11 Chemistry — Equilibrium (Liquid–vapour equilibrium & temperature dependence)",
            ],
            "glossary": [
                {"term": "Relative Humidity (RH)", "definition": "Percentage of maximum possible water vapour that air can hold at its current temperature."},
                {"term": "Specific Humidity (QV)", "definition": "Actual mass of water vapour (in grams) present inside 1 kilogram of moist air (independent of temperature)."},
                {"term": "Saturation Vapour Pressure", "definition": "Maximum partial pressure water vapour can exert in equilibrium with liquid water; rises exponentially with temperature."},
                {"term": "Dew Point", "definition": "Temperature to which air must be cooled at constant pressure to reach 100% RH and begin condensing."},
            ],
            "follow_up_questions": [
                "How does humidity differ between coastal and inland cities?",
                "Does rainfall vary between different years?",
                "Is Earth's temperature increasing?",
            ],
        }

    if cat == "sea_level":
        return {
            "what_is_measured": (
                "Global Mean Sea Level (GMSL) anomaly measured from space by precision radar altimeter satellites "
                "(TOPEX/Poseidon, Jason-1/2/3, Sentinel-6) bouncing microwave pulses off the ocean surface and timing the echo."
            ),
            "why_it_matters": (
                "Over 600 million people globally live in low-lying coastal zones, including major Indian cities like Mumbai, Kolkata, Kochi, and Chennai. "
                "Even centimetres of sea-level rise amplify storm surges, coastal erosion, and saltwater intrusion into freshwater aquifers."
            ),
            "what_units_mean": (
                "Values are in millimetres (mm) relative to the multi-mission baseline. Because satellites measure distance to ±few cm over thousands of orbits, "
                "global averages reach sub-millimetre precision. Remember: 100 mm = 10 cm = 0.1 metre."
            ),
            "how_to_read_graph": (
                "Time runs left to right since 1993. The vertical axis shows the cumulative rise in millimetres. "
                "Check if the curve is curving slightly upward — a steeper slope in recent decades indicates acceleration."
            ),
            "observed_patterns": (
                f"Between {start_d} and {end_d}, global mean sea level changed from {start_v:+.1f} mm to {end_v:+.1f} mm "
                f"(a total shift of {end_v - start_v:+.1f} mm). The average rate is {slope_str} "
                f"({slope_dec / 10:.2f} mm/year!)." if slope_dec is not None else
                f"Between {start_d} and {end_d}, global mean sea level changed from {start_v:+.1f} mm to {end_v:+.1f} mm."
            ),
            "supported_conclusions": (
                "Satellite altimetry firmly establishes a sustained rise in global mean sea level since 1993. "
                "Physics explains this via two dominant mechanisms: (1) thermal expansion of warming ocean water (ΔV = V₀γΔT) and "
                "(2) meltwater entering the oceans from land-based glaciers and ice sheets (Greenland & Antarctica)."
            ),
            "data_limitations": " ".join(meta.get("limitations", [])),
            "ncert_connections": [
                "Class 11 Physics — Thermal Expansion of Liquids (ΔV = V₀γΔT)",
                "Class 11 Physics — Fluids & Archimedes' Principle (Why melting floating sea ice doesn't raise sea level directly, unlike land glaciers!)",
                "Class 11 Physics — Electromagnetic Waves (Radar altimetry: distance = c × t / 2)",
            ],
            "glossary": [
                {"term": "Radar Altimetry", "definition": "Measuring sea-surface height by transmitting a radar pulse from a satellite and timing its reflection (d = c·t/2)."},
                {"term": "Thermal Expansion", "definition": "Increase in water volume as ocean temperature rises, contributing roughly one-third to one-half of observed sea-level rise."},
                {"term": "Land Ice vs Sea Ice", "definition": "Glaciers/ice sheets sit on land and add new water when melting; floating sea ice already displaces its own weight of water."},
                {"term": "Storm Surge", "definition": "Abnormal rise of seawater pushed onshore by cyclone winds, sitting atop whatever the baseline sea level is."},
            ],
            "follow_up_questions": [
                "How is sea level changing?",
                "Is Earth's temperature increasing?",
                "How is ocean heat content changing?",
            ],
        }

    if cat == "solar":
        return {
            "what_is_measured": (
                "The International Sunspot Number (Version 2.0) — a daily/monthly/yearly count of dark magnetic regions (sunspots) "
                "and sunspot groups visible across the Sun's photosphere, maintained by WDC-SILSO since 1700."
            ),
            "why_it_matters": (
                "Sunspots track the Sun's magnetic dynamo and space weather (solar flares and coronal mass ejections that can disturb satellites and power grids). "
                "Crucially for climate science, comparing solar cycles with global temperature lets students *test* whether the Sun explains modern warming."
            ),
            "what_units_mean": (
                "Sunspot number is a dimensionless weighted index R = k(10g + s), where g is the number of sunspot groups, s is individual spots, "
                "and k is an observer calibration factor. A value of 0 means a completely spotless Sun (solar minimum)."
            ),
            "how_to_read_graph": (
                "Look for the rhythmic rise and fall of peaks and valleys — each peak-to-peak crest takes roughly 11 years (the Schwabe cycle). "
                "Notice how peak heights vary across centuries (e.g., very quiet 1800–1830 Dalton Minimum vs strong 1957–58 Cycle 19 peak)."
            ),
            "observed_patterns": (
                f"Over {start_d} to {end_d}, the sunspot index ranged from {min_v:.1f} ({min_d}) to {max_v:.1f} ({max_d}), "
                f"with an overall mean of {mean_v:.1f}. Unlike CO₂ or global temperature, solar activity oscillates around a steady range "
                "rather than climbing continuously upward in recent decades."
            ),
            "supported_conclusions": (
                "Solar activity clearly fluctuates cyclically every ~11 years and varies in peak amplitude between cycles. "
                "Because solar activity has NOT shown a sustained upward trend since ~1960 while Earth's temperature climbed steeply, "
                "solar cycles alone cannot account for recent global warming."
            ),
            "data_limitations": " ".join(meta.get("limitations", [])),
            "ncert_connections": [
                "Class 11 Physics — Oscillations & Waves (Periodic signals, Amplitude, Cycle period)",
                "Class 12 Physics — Magnetism & Electromagnetic Waves (Solar magnetic fields & radiation)",
                "Class 11 Geography — Solar Radiation (Insolation & Earth's energy input)",
            ],
            "glossary": [
                {"term": "Sunspot", "definition": "Temporarily cooler, darker region on the Sun's photosphere caused by intense magnetic flux suppressing convection."},
                {"term": "Schwabe Cycle (~11 yr)", "definition": "Periodic ~11-year rise and fall in sunspot count (part of a full ~22-year magnetic polarity reversal, the Hale cycle)."},
                {"term": "Total Solar Irradiance (TSI)", "definition": "Solar power received per unit area at the top of Earth's atmosphere (~1,361 W/m², varying only by ~0.1% over a solar cycle)."},
                {"term": "Space Weather", "definition": "Disturbances in Earth's magnetosphere/ionosphere caused by solar flares and coronal mass ejections (CMEs)."},
            ],
            "follow_up_questions": [
                "How does solar activity change over time?",
                "Can solar activity explain recent global warming?",
                "Is Earth's temperature increasing?",
            ],
        }

    # "other" category: CH4, N2O, Arctic sea ice, Ocean Heat Content
    if ds_id == "arctic_sea_ice_sep":
        return {
            "what_is_measured": "Annual September minimum Arctic sea-ice extent measured by passive-microwave satellites since 1979 (ocean area with ≥15% ice cover).",
            "why_it_matters": "Arctic sea ice acts like a giant mirror reflecting sunlight (high albedo ~0.6–0.8). When it shrinks, dark ocean water absorbs far more heat (albedo ~0.06), amplifying Arctic warming.",
            "what_units_mean": "Million square kilometres (million km²). For scale, India's entire land area is ~3.29 million km²!",
            "how_to_read_graph": "Every bar/point represents September — the end of the Arctic summer melt season. Compare the 1980s levels against recent decades.",
            "observed_patterns": f"From {start_d} ({start_v:.2f} million km²) to {end_d} ({end_v:.2f} million km²), the linear trend is {slope_str}. Lowest minimum: {min_v:.2f} million km² in {min_d}.",
            "supported_conclusions": "The satellite record shows a clear, substantial decline in late-summer Arctic sea-ice extent over the past four decades.",
            "data_limitations": " ".join(meta.get("limitations", [])),
            "ncert_connections": [
                "Class 11 Geography — Heat Budget & Albedo",
                "Class 11 Physics — Optics (Reflection vs Absorption) & Archimedes' Principle",
            ],
            "glossary": [
                {"term": "Albedo", "definition": "Fraction of incoming solar radiation reflected by a surface (bright ice reflects much more than dark seawater)."},
                {"term": "Ice-Albedo Feedback", "definition": "Positive feedback loop: warming melts ice → darker water absorbs more sunlight → further warming."},
            ],
            "follow_up_questions": [
                "How is Arctic sea ice changing?",
                "Is Earth's temperature increasing?",
                "How is sea level changing?",
            ],
        }
    if ds_id == "ocean_heat_content_global":
        return {
            "what_is_measured": "Yearly heat energy anomaly stored in the upper 2,000 metres of all global oceans (NOAA World Ocean Atlas).",
            "why_it_matters": "Over 90% of the excess heat trapped by greenhouse gases goes into the oceans, NOT the air! Ocean heat fuels marine heatwaves, coral bleaching, stronger cyclones, and thermal expansion sea-level rise.",
            "what_units_mean": "10²² Joules (10 zettajoules). One unit (10²² J) is vastly greater than humanity's annual global energy use (~0.06 × 10²² J).",
            "how_to_read_graph": "Values show extra thermal energy relative to NOAA's historical reference mean. A rising curve indicates continuous net heat uptake by Earth's climate system.",
            "observed_patterns": f"From {start_d} ({start_v:+.2f} ×10²² J) to {end_d} ({end_v:+.2f} ×10²² J), the trend is {slope_str}. Peak stored energy: {max_v:+.2f} ×10²² J in {max_d}.",
            "supported_conclusions": "Earth's oceans have absorbed a massive, accelerating amount of heat since the mid-20th century, providing one of the clearest indicators of planetary energy imbalance.",
            "data_limitations": " ".join(meta.get("limitations", [])),
            "ncert_connections": [
                "Class 11 Physics — Calorimetry (Q = m·c·ΔT)",
                "Class 11 Physics — Thermodynamics (Energy Conservation & Heat Storage)",
            ],
            "glossary": [
                {"term": "Zettajoule (ZJ)", "definition": "10²¹ Joules — an enormous SI unit used for planetary-scale energy budgets."},
                {"term": "Argo Float", "definition": "Autonomous robotic profiling float measuring ocean temperature and salinity down to 2,000 m."},
            ],
            "follow_up_questions": [
                "How is ocean heat content changing?",
                "How is sea level changing?",
                "Is Earth's temperature increasing?",
            ],
        }
    # CH4 or N2O
    gas_name = "Methane (CH₄)" if "ch4" in ds_id else "Nitrous Oxide (N₂O)"
    return {
        "what_is_measured": f"Global average dry-air mole fraction of {gas_name}, an important non-CO₂ greenhouse gas monitored by NOAA GML.",
        "why_it_matters": f"Although far less abundant than CO₂, {gas_name} molecules absorb infrared radiation much more strongly per molecule, making it a critical contributor to total radiative forcing.",
        "what_units_mean": "ppb stands for parts per billion (1 ppb = 0.001 ppm). Using ppb keeps values readable instead of writing decimals like 1.9 ppm.",
        "how_to_read_graph": "Notice both seasonal ripples (linked to atmospheric chemistry/soils) and the long-term multi-decade trend line.",
        "observed_patterns": f"Between {start_d} ({start_v:.1f} ppb) and {end_d} ({end_v:.1f} ppb), {gas_name} changed by {end_v - start_v:+.1f} ppb at an average linear rate of {slope_str}.",
        "supported_conclusions": f"Global background {gas_name} has increased steadily across the observational record, adding further radiative forcing on top of CO₂.",
        "data_limitations": " ".join(meta.get("limitations", [])),
        "ncert_connections": [
            "Class 11 Chemistry — Hydrocarbons / Nitrogen Compounds & Environmental Chemistry",
            "Class 11 Chemistry — Mole Fraction & Concentration Units (ppm vs ppb)",
        ],
        "glossary": [
            {"term": "ppb (Parts Per Billion)", "definition": "Number of target gas molecules per 1,000,000,000 dry air molecules (1 ppm = 1,000 ppb)."},
            {"term": "Radiative Forcing", "definition": "Change in Earth's net incoming minus outgoing energy flux (in W/m²) caused by gases, aerosols, or solar output."},
        ],
        "follow_up_questions": [
            "How is methane changing compared with CO2?",
            "How has atmospheric CO2 changed?",
            "Is there a relationship between temperature and CO2?",
        ],
    }
