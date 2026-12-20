# Scientific Methodology & Class 11–12 Pedagogy

ENVICOTE is built for Indian Class 11 and Class 12 science students (NCERT Physics, Chemistry, Biology, and Geography level).

## Core Pedagogical Rules

1. **Teach evidence interpretation, not just answers.**
   Every dataset and visualization follows a 7-part learning framework:
   - What is being measured?
   - Why is this measurement important?
   - What do the units mean?
   - How should the graph be interpreted?
   - What patterns can be observed?
   - What scientific conclusions can be supported?
   - What are the limitations of the available data?

2. **Connect to familiar Class 11–12 concepts.**
   - **Temperature & CO₂**: Infrared absorption, vibrational modes of polyatomic molecules (greenhouse effect), blackbody radiation / energy balance, Stefan–Boltzmann law, baseline anomalies.
   - **Carbon Cycle**: Photosynthesis vs cellular respiration driving the annual Keeling Curve oscillation.
   - **Air Quality Index (AQI)**: Explicitly clarify that AQI is a *dimensionless piecewise index* (not a direct mass concentration like µg/m³), mapped from pollutant concentrations such as PM2.5 and PM10.
   - **Rainfall & Humidity**: Saturated vapour pressure, Clausius–Clapeyron relation (qualitative: warmer air holds more water vapour), relative humidity (%) vs specific humidity (g/kg), Southwest Monsoon winds & orographic lift.
   - **Sea Level**: Thermal expansion of liquids (`ΔV = V₀ γ ΔT`) combined with melting of land-based glaciers and ice sheets (note: melting floating sea ice does not directly raise sea level by Archimedes' principle!).
   - **Solar Activity**: Magnetic sunspot cycles (~11-year Schwabe cycle), Total Solar Irradiance (W/m²), electromagnetic spectrum & space weather.
   - **Correlation vs Causation**: Cross-dataset scatter plots show Pearson `r` and `R²` while reminding students that statistical correlation alone requires physical mechanism and control of confounding variables to infer causation.

3. **Scientific Honesty & Uncertainty**
   - Missing data values (e.g., `-99.99`, `***`, `NaN`) are filtered and logged explicitly—never fabricated or silently interpolated.
   - Historical records, atmospheric reanalysis data (such as NASA POWER or Copernicus CAMS), and freshly retrieved API responses are explicitly distinguished.
   - Out-of-scope questions are refused transparently with an explanation of what dataset is missing.
