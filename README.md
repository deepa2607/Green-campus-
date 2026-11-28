# GreenCampus – Smart Campus Sustainability Monitoring & Analytics

Streamlit dashboard for CHRIST (Deemed to be University), Bengaluru.
Domain: Smart Campus Management · Environmental Sustainability · Data Analytics
Sub-domain: Green Computing and Sustainable Resource Management

## Run in Visual Studio / VS Code
```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt
streamlit run app.py
```

## Pages
Overview · Energy · Water · Waste · Carbon footprint · Air & solar · Insights & forecast · Reports

## Rubric mapping
| Rubric | What to show |
|---|---|
| Topic selection | Campus sustainability: energy, water, waste, carbon (aligned with UN SDGs 6, 7, 11, 12, 13) |
| Implementation | Streamlit multipage layout, Plotly charts, pandas analytics, CSV exports, custom CSS theme |
| Innovation / real-time | Live 3-second refresh (`st.fragment`), live Open-Meteo weather, solar radiation and air quality, solar forecast, what-if simulator, anomaly alerts, Green Score |
| Concept clarity (viva) | See "How it works" below |

## How it works
* **Live data (real):** Open-Meteo Weather + Air Quality APIs for the campus coordinates. No API key. Cached 15 minutes.
* **Campus meters (simulated):** `data.py` generates hourly electricity and water for 6 buildings, solar output, and daily waste using realistic daily profiles (academic, library, hostel, canteen, sports). Three faults are injected so the alerts have something to find. To use real data, replace `build_history()` and `live_point()` with your CSV or sensor feed.
* **Anomaly detection:** robust z-score (median and MAD) per building, hour and weekday/weekend. Flag when z > 4 and excess > 25%.
* **Forecast:** weekday-adjusted linear trend on the last 28 days, 14 days ahead, 95% band from residuals.
* **Carbon:** grid kWh × emission factor (default 0.71 kg/kWh, editable). Solar used on campus is subtracted from grid draw. 1 tree ≈ 21 kg CO₂/year.
* **Green Score (0–100):** energy cut vs 15% target (30%), solar share vs 30% (25%), waste segregation vs 90% (25%), water cut vs 10% (20%).
* **Solar output:** capacity × 0.82 performance ratio × radiation / 1000.

## Deploy (Streamlit Community Cloud)
1. Push this folder to GitHub (keep `app.py`, `data.py`, `requirements.txt`, `.streamlit/config.toml` in the repo root).
2. Go to share.streamlit.io, choose the repo, set main file to `app.py`, deploy.
3. Submit the GitHub link and the app link in Google Classroom.

Design references: EcoSync, EcoTrack and Carbonlytics dashboards on Dribbble (forest-green palette, rounded white cards, dark accent card).