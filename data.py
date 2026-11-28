"""Data layer for GreenCampus.

* Campus sensors (energy, water, solar, waste) are SIMULATED with realistic daily
  profiles, so the app runs anywhere. Replace `build_history()` / `live_point()`
  with your meter / IoT / CSV feed to go fully real.
* Weather, solar radiation and air quality are REAL, live data from the free
  Open-Meteo APIs (no API key needed) for the CHRIST University location.
"""
from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import requests
import streamlit as st

# CHRIST (Deemed to be University), Hosur Road, Bengaluru
LAT, LON = 12.9346, 77.6061
SOLAR_CAPACITY_KW = 300.0
SANCTIONED_DEMAND_KW = 420.0
HISTORY_DAYS = 60

# kw = peak electrical load, water = peak water use (kL per hour)
BUILDINGS = {
    "Central Block":   dict(kind="academic", kw=95, water=3.0),
    "Block III":       dict(kind="academic", kw=70, water=2.2),
    "Library":         dict(kind="library",  kw=60, water=1.2),
    "Hostels":         dict(kind="hostel",   kw=85, water=9.5),
    "Cafeteria":       dict(kind="canteen",  kw=55, water=4.5),
    "Sports Complex":  dict(kind="sports",   kw=35, water=2.5),
}


def now_ist() -> pd.Timestamp:
    return pd.Timestamp(datetime.now(ZoneInfo("Asia/Kolkata")).replace(tzinfo=None))


def _g(h, m, s):
    return np.exp(-0.5 * ((np.asarray(h, float) - m) / s) ** 2)


def profile(kind: str, h, weekend) -> np.ndarray:
    """Typical 0..1 usage curve for a building type at hour-of-day h."""
    h = np.asarray(h, float)
    wk = np.asarray(weekend, bool)
    if kind == "academic":
        p = np.where(wk, 0.22 + 0.12 * _g(h, 12, 3), 0.28 + 0.72 * _g(h, 13, 3.6))
    elif kind == "library":
        p = np.where(wk, 0.20 + 0.50 * _g(h, 14, 3.5), 0.25 + 0.75 * _g(h, 14, 4.2))
    elif kind == "hostel":
        p = 0.40 + 0.60 * np.clip(0.6 * _g(h, 7, 1.8) + _g(h, 21, 2.8), 0, 1)
        p = np.where(wk, p * 1.05, p)
    elif kind == "canteen":
        p = 0.15 + 0.85 * np.clip(_g(h, 9, 1.2) + _g(h, 13, 1.6) + _g(h, 18, 1.3), 0, 1)
        p = np.where(wk, p * 0.75, p)
    else:  # sports
        p = 0.18 + 0.82 * np.clip(_g(h, 6.5, 1.4) + _g(h, 17.5, 2.0), 0, 1)
        p = np.where(wk, p * 1.2, p)
    return np.clip(p, 0, 1.2)


def sun_curve(h) -> np.ndarray:
    h = np.asarray(h, float)
    return np.where((h >= 6) & (h <= 18), np.clip(np.sin(np.pi * (h - 6) / 12), 0, None) ** 1.2, 0.0)


@st.cache_data(show_spinner=False)
def build_history(end_key: str):
    """60 days of hourly campus data. end_key (current hour) refreshes the cache hourly."""
    end = pd.Timestamp(end_key)
    idx = pd.date_range(end=end, periods=HISTORY_DAYS * 24, freq="h")
    rng = np.random.default_rng(42)
    h = idx.hour.values
    wk = (idx.dayofweek >= 5)
    day_i = (idx - idx[0]).total_seconds().values / 86400  # 0..60
    e_trend = 1 - 0.0022 * day_i   # energy-saving initiatives
    w_trend = 1 - 0.0012 * day_i
    date_arr = idx.normalize()
    last_day = end.normalize()

    rows = []
    for name, b in BUILDINGS.items():
        p = profile(b["kind"], h, wk)
        energy = b["kw"] * p * e_trend * (1 + rng.normal(0, 0.04, len(idx)))
        water = b["water"] * p * w_trend * (1 + rng.normal(0, 0.06, len(idx)))
        if name == "Library":      # AC left on overnight, 5 days ago
            m = (date_arr == last_day - pd.Timedelta(days=5)) & (h >= 0) & (h <= 4)
            energy = np.where(m, energy + 38, energy)
        if name == "Hostels":      # night-time pipe leak, 3 days ago
            m = (date_arr == last_day - pd.Timedelta(days=3)) & (h >= 1) & (h <= 5)
            water = np.where(m, water + 6.5, water)
        if name == "Cafeteria":    # equipment left running, yesterday
            m = (date_arr == last_day - pd.Timedelta(days=1)) & (h >= 15) & (h <= 17)
            energy = np.where(m, energy + 28, energy)
        rows.append(pd.DataFrame({"ts": idx, "building": name,
                                  "energy_kwh": np.clip(energy, 0, None),
                                  "water_kl": np.clip(water, 0, None)}))
    hist = pd.concat(rows, ignore_index=True)

    cloud = dict(zip(idx.normalize().unique(), rng.uniform(0.55, 1.0, HISTORY_DAYS + 1)))
    cf = np.array([cloud[d] for d in date_arr])
    solar_kw = SOLAR_CAPACITY_KW * 0.82 * sun_curve(h + 0.5) * cf * (1 + rng.normal(0, 0.05, len(idx)))
    solar = pd.DataFrame({"ts": idx, "solar_kwh": np.clip(solar_kw, 0, None)})

    days = pd.date_range(end=end.normalize(), periods=HISTORY_DAYS, freq="D")
    wkd = (days.dayofweek < 5).astype(float)
    k = np.arange(HISTORY_DAYS)
    n = lambda s: 1 + rng.normal(0, s, HISTORY_DAYS)
    waste = pd.DataFrame({
        "ts": days,
        "wet": (230 + 160 * wkd) * n(0.07),
        "dry": (90 + 110 * wkd) * n(0.08),
        "plastic": (25 + 45 * wkd) * n(0.1) * (1 - 0.0025 * k),
        "ewaste": np.where(rng.random(HISTORY_DAYS) < 0.12, rng.uniform(15, 45, HISTORY_DAYS), rng.uniform(0, 4, HISTORY_DAYS)),
        "garden": (70 + 30 * wkd) * n(0.1),
    })
    waste["total"] = waste[["wet", "dry", "plastic", "ewaste", "garden"]].sum(axis=1)
    waste["segregation_pct"] = np.clip(72 + 0.27 * k + rng.normal(0, 1.5, HISTORY_DAYS), 0, 99)
    waste["composted"] = 0.85 * (waste.wet + waste.garden)
    waste["recycled"] = 0.8 * (waste.dry + waste.plastic) + waste.ewaste
    waste["diverted_pct"] = (waste.composted + waste.recycled) / waste.total * 100
    return hist, solar, waste


def live_point(ts: pd.Timestamp, radiation_wm2: float | None = None) -> dict:
    """One instantaneous campus reading (what an IoT gateway would push every few seconds)."""
    h = ts.hour + ts.minute / 60 + ts.second / 3600
    wk = ts.dayofweek >= 5
    day_i = HISTORY_DAYS
    rng = np.random.default_rng()
    load, water = 0.0, 0.0
    per_b = {}
    for name, b in BUILDINGS.items():
        p = float(profile(b["kind"], h, wk))
        kw = b["kw"] * p * (1 - 0.0022 * day_i) * (1 + rng.normal(0, 0.025))
        load += kw
        per_b[name] = kw
        water += b["water"] * p * (1 - 0.0012 * day_i) * 1000 / 60 * (1 + rng.normal(0, 0.04))  # L/min
    if radiation_wm2 is not None:
        solar = SOLAR_CAPACITY_KW * 0.82 * max(radiation_wm2, 0) / 1000
    else:
        solar = SOLAR_CAPACITY_KW * 0.82 * float(sun_curve(h)) * 0.85
    solar *= 1 + rng.normal(0, 0.02)
    soc = float(np.interp(h, [0, 6, 14, 24], [55, 30, 92, 55]))
    return dict(ts=ts, load=load, solar=max(solar, 0), water_lpm=water, battery=soc, by_building=per_b)


# ----------------------------------------------------------------- live APIs
@st.cache_data(ttl=900, show_spinner=False)
def fetch_weather() -> dict:
    try:
        r = requests.get("https://api.open-meteo.com/v1/forecast", timeout=6, params=dict(
            latitude=LAT, longitude=LON, timezone="Asia/Kolkata", forecast_days=2,
            current="temperature_2m,relative_humidity_2m,cloud_cover,wind_speed_10m,shortwave_radiation",
            hourly="temperature_2m,shortwave_radiation,cloud_cover"))
        r.raise_for_status()
        j = r.json()
        hourly = pd.DataFrame(j["hourly"])
        hourly["time"] = pd.to_datetime(hourly["time"])
        return dict(ok=True, current=j["current"], hourly=hourly)
    except Exception:
        t = pd.date_range(now_ist().floor("D"), periods=48, freq="h")
        rad = 850 * sun_curve(t.hour.values + 0.5) * 0.8
        hourly = pd.DataFrame({"time": t, "temperature_2m": 24 + 6 * sun_curve(t.hour.values + 0.5),
                               "shortwave_radiation": rad, "cloud_cover": 45})
        h = now_ist().hour
        cur = dict(temperature_2m=float(hourly.temperature_2m.iloc[h]), relative_humidity_2m=62,
                   cloud_cover=45, wind_speed_10m=9.0, shortwave_radiation=float(rad[h]))
        return dict(ok=False, current=cur, hourly=hourly)


@st.cache_data(ttl=900, show_spinner=False)
def fetch_air() -> dict:
    try:
        r = requests.get("https://air-quality-api.open-meteo.com/v1/air-quality", timeout=6, params=dict(
            latitude=LAT, longitude=LON, timezone="Asia/Kolkata", past_days=1, forecast_days=1,
            current="us_aqi,pm2_5,pm10,nitrogen_dioxide,ozone",
            hourly="pm2_5,us_aqi"))
        r.raise_for_status()
        j = r.json()
        hourly = pd.DataFrame(j["hourly"])
        hourly["time"] = pd.to_datetime(hourly["time"])
        return dict(ok=True, current=j["current"], hourly=hourly)
    except Exception:
        t = pd.date_range(end=now_ist().floor("h"), periods=48, freq="h")
        pm = 16 + 8 * _g(t.hour.values, 8, 2.5) + 6 * _g(t.hour.values, 20, 2.5)
        hourly = pd.DataFrame({"time": t, "pm2_5": pm, "us_aqi": pm * 3.2})
        cur = dict(us_aqi=62, pm2_5=18.0, pm10=34.0, nitrogen_dioxide=14.0, ozone=45.0)
        return dict(ok=False, current=cur, hourly=hourly)


def aqi_label(aqi: float) -> tuple[str, str]:
    for lim, label, tone in [(50, "Good", "good"), (100, "Moderate", "warn"),
                             (150, "Unhealthy for sensitive groups", "warn"),
                             (200, "Unhealthy", "bad")]:
        if aqi <= lim:
            return label, tone
    return "Very unhealthy", "bad"