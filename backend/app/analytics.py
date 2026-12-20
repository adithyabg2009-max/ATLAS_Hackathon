"""Pandas & NumPy scientific analytics engine for ENVICOTE.

All statistics are computed strictly from real loaded dataset rows.
Missing values are never fabricated or silently interpolated.
"""
from __future__ import annotations

import math
from typing import Any, Optional

import numpy as np
import pandas as pd


def compute_linear_trend(x: np.ndarray, y: np.ndarray) -> dict[str, Optional[float]]:
    """Compute ordinary least-squares linear regression (y = slope * x + intercept)."""
    mask = np.isfinite(x) & np.isfinite(y)
    xv = x[mask]
    yv = y[mask]
    if len(xv) < 3 or np.std(xv) == 0:
        return {
            "slope": None,
            "intercept": None,
            "r_value": None,
            "r_squared": None,
        }
    slope, intercept = np.polyfit(xv, yv, 1)
    if np.std(yv) == 0:
        r_value = 0.0
    else:
        r_value = float(np.corrcoef(xv, yv)[0, 1])
    return {
        "slope": float(slope),
        "intercept": float(intercept),
        "r_value": r_value,
        "r_squared": float(r_value ** 2),
    }


def compute_series_stats(df: pd.DataFrame, x_col: str = "year") -> dict[str, Any]:
    """Compute comprehensive descriptive and trend statistics for a numeric series."""
    clean = df.dropna(subset=["value"]).copy()
    if clean.empty:
        raise ValueError("No valid numerical observations available in the selected range.")

    # Pick continuous time coordinate for accurate trend slopes
    if "decimal_year" in clean.columns and clean["decimal_year"].notna().all():
        x_vals = clean["decimal_year"].astype(float).to_numpy()
    elif "year" in clean.columns and clean["year"].notna().all() and clean["year"].nunique() > 1:
        x_vals = clean["year"].astype(float).to_numpy()
    else:
        x_vals = np.arange(len(clean), dtype=float)

    y_vals = clean["value"].astype(float).to_numpy()
    reg = compute_linear_trend(x_vals, y_vals)

    slope_year: Optional[float] = None
    slope_decade: Optional[float] = None
    direction: Optional[str] = None
    if reg["slope"] is not None:
        if "decimal_year" in clean.columns or (
            "year" in clean.columns and clean["year"].nunique() > 1
        ):
            slope_year = round(reg["slope"], 5)
            slope_decade = round(reg["slope"] * 10.0, 4)
        else:
            # Daily series (e.g. AQI 60 days): slope per observation/day
            slope_year = round(reg["slope"], 4)
            slope_decade = None
        if abs(reg["slope"]) < 1e-6:
            direction = "essentially flat"
        elif reg["slope"] > 0:
            direction = "increasing"
        else:
            direction = "decreasing"

    start_idx = clean.index[0]
    end_idx = clean.index[-1]
    start_val = float(clean.loc[start_idx, "value"])
    end_val = float(clean.loc[end_idx, "value"])
    min_pos = int(np.argmin(y_vals))
    max_pos = int(np.argmax(y_vals))

    change_total = end_val - start_val
    change_percent = (change_total / abs(start_val) * 100.0) if abs(start_val) > 1e-9 else None

    trendline: list[dict[str, Any]] = []
    if reg["slope"] is not None and reg["intercept"] is not None:
        fit_y = reg["slope"] * x_vals + reg["intercept"]
        for i in range(len(clean)):
            trendline.append({
                "date": str(clean.iloc[i]["date"]),
                "y": round(float(fit_y[i]), 4),
            })

    stats = {
        "slope_per_year": slope_year,
        "slope_per_decade": slope_decade,
        "r_squared": round(reg["r_squared"], 4) if reg["r_squared"] is not None else None,
        "intercept": round(reg["intercept"], 4) if reg["intercept"] is not None else None,
        "direction": direction,
        "change_total": round(change_total, 4),
        "change_percent": round(change_percent, 2) if change_percent is not None else None,
        "start_date": str(clean.loc[start_idx, "date"]),
        "end_date": str(clean.loc[end_idx, "date"]),
        "start_value": round(start_val, 4),
        "end_value": round(end_val, 4),
        "mean_value": round(float(np.mean(y_vals)), 4),
        "min_value": round(float(y_vals[min_pos]), 4),
        "min_date": str(clean.iloc[min_pos]["date"]),
        "max_value": round(float(y_vals[max_pos]), 4),
        "max_date": str(clean.iloc[max_pos]["date"]),
        "std_dev": round(float(np.std(y_vals, ddof=1)) if len(y_vals) > 1 else 0.0, 4),
        "sample_size": int(len(clean)),
    }
    return {"stats": stats, "trendline": trendline, "raw_reg": reg}


def compute_monthly_climatology(df: pd.DataFrame) -> list[dict[str, Any]]:
    """Average observations by calendar month (1..12) for seasonal pattern teaching."""
    if "month" not in df.columns or df["month"].isna().all():
        return []
    month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    grouped = df.dropna(subset=["value", "month"]).groupby("month")["value"].agg(["mean", "min", "max", "count"])
    result: list[dict[str, Any]] = []
    for m in range(1, 13):
        if m in grouped.index:
            row = grouped.loc[m]
            result.append({
                "month": m,
                "label": month_names[m - 1],
                "mean": round(float(row["mean"]), 3),
                "min": round(float(row["min"]), 3),
                "max": round(float(row["max"]), 3),
                "count": int(row["count"]),
            })
    return result


def compute_correlation(df_x: pd.DataFrame, df_y: pd.DataFrame, key_col: str = "year") -> dict[str, Any]:
    """Align two verified annual datasets by exact year and compute Pearson r, R^2, OLS fit."""
    ax = df_x.groupby(key_col, as_index=False)["value"].mean().rename(columns={"value": "x_val"})
    ay = df_y.groupby(key_col, as_index=False)["value"].mean().rename(columns={"value": "y_val"})
    merged = pd.merge(ax, ay, on=key_col, how="inner").dropna().sort_values(key_col)
    if len(merged) < 5:
        raise ValueError("Not enough overlapping observations to run a reliable correlation analysis.")

    xv = merged["x_val"].astype(float).to_numpy()
    yv = merged["y_val"].astype(float).to_numpy()
    reg = compute_linear_trend(xv, yv)
    r_val = reg["r_value"] if reg["r_value"] is not None else 0.0
    abs_r = abs(r_val)
    if abs_r >= 0.85:
        strength = "very strong"
    elif abs_r >= 0.65:
        strength = "strong"
    elif abs_r >= 0.40:
        strength = "moderate"
    elif abs_r >= 0.20:
        strength = "weak"
    else:
        strength = "very weak / negligible"

    sign = "positive" if r_val >= 0 else "negative"
    x_line = np.linspace(float(xv.min()), float(xv.max()), 50)
    y_line = (reg["slope"] or 0.0) * x_line + (reg["intercept"] or 0.0)

    return {
        "years": [int(v) for v in merged[key_col].tolist()],
        "x": [round(float(v), 4) for v in xv.tolist()],
        "y": [round(float(v), 4) for v in yv.tolist()],
        "start_year": int(merged[key_col].min()),
        "end_year": int(merged[key_col].max()),
        "n": int(len(merged)),
        "r": round(r_val, 4),
        "r_squared": round(reg["r_squared"] or 0.0, 4),
        "slope": round(reg["slope"] or 0.0, 6),
        "intercept": round(reg["intercept"] or 0.0, 4),
        "strength": strength,
        "sign": sign,
        "line_x": [round(float(v), 4) for v in x_line.tolist()],
        "line_y": [round(float(v), 4) for v in y_line.tolist()],
    }


def detect_solar_cycles(df: pd.DataFrame) -> dict[str, Any]:
    """Identify local maxima in the yearly sunspot record to measure Schwabe cycle spacing."""
    clean = df.dropna(subset=["year", "value"]).sort_values("year").reset_index(drop=True)
    years = clean["year"].astype(int).to_numpy()
    vals = clean["value"].astype(float).to_numpy()

    # Smooth slightly with 3-year moving average to avoid noisy double-peaks
    if len(vals) >= 5:
        smooth = pd.Series(vals).rolling(window=3, center=True, min_periods=1).mean().to_numpy()
    else:
        smooth = vals

    peaks: list[dict[str, Any]] = []
    min_spacing = 7  # Solar cycles range ~9-14 years
    for i in range(2, len(smooth) - 2):
        window = smooth[max(0, i - 4): min(len(smooth), i + 5)]
        if smooth[i] >= np.max(window) and vals[i] > 35:
            if peaks and (int(years[i]) - peaks[-1]["year"]) < min_spacing:
                if vals[i] > peaks[-1]["value"]:
                    peaks[-1] = {"year": int(years[i]), "value": round(float(vals[i]), 1)}
            else:
                peaks.append({"year": int(years[i]), "value": round(float(vals[i]), 1)})

    spacings = [peaks[i]["year"] - peaks[i - 1]["year"] for i in range(1, len(peaks))]
    avg_cycle = round(float(np.mean(spacings)), 2) if spacings else None
    min_cycle = int(min(spacings)) if spacings else None
    max_cycle = int(max(spacings)) if spacings else None
    highest_peak = max(peaks, key=lambda p: p["value"]) if peaks else None

    return {
        "peak_count": len(peaks),
        "peaks": peaks,
        "recent_peaks": peaks[-6:] if len(peaks) > 6 else peaks,
        "avg_cycle_years": avg_cycle,
        "min_cycle_years": min_cycle,
        "max_cycle_years": max_cycle,
        "highest_peak": highest_peak,
    }


def compute_period_comparison(df: pd.DataFrame, split_years: int = 30) -> dict[str, Any]:
    """Compare earliest window vs most recent window of a time series."""
    clean = df.dropna(subset=["value"]).copy()
    if len(clean) < 10:
        return {}
    n = min(split_years, len(clean) // 3)
    if n < 2:
        return {}
    early = clean.iloc[:n]
    late = clean.iloc[-n:]
    early_mean = float(early["value"].mean())
    late_mean = float(late["value"].mean())
    return {
        "early_range": f"{early.iloc[0]['date']}–{early.iloc[-1]['date']}",
        "early_mean": round(early_mean, 3),
        "late_range": f"{late.iloc[0]['date']}–{late.iloc[-1]['date']}",
        "late_mean": round(late_mean, 3),
        "difference": round(late_mean - early_mean, 3),
    }


def compute_variability_metrics(df: pd.DataFrame) -> dict[str, Any]:
    """Quantify inter-annual variability (std dev, coefficient of variation, range)."""
    vals = df.dropna(subset=["value"])["value"].astype(float).to_numpy()
    mean = float(np.mean(vals))
    std = float(np.std(vals, ddof=1)) if len(vals) > 1 else 0.0
    cv = (std / abs(mean) * 100.0) if abs(mean) > 1e-9 else 0.0
    return {
        "mean": round(mean, 2),
        "std_dev": round(std, 2),
        "cv_percent": round(cv, 1),
        "range": round(float(np.max(vals) - np.min(vals)), 2),
    }


def format_num(val: Optional[float], decimals: int = 2) -> str:
    if val is None or (isinstance(val, float) and math.isnan(val)):
        return "N/A"
    return f"{val:.{decimals}f}"
