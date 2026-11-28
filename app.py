"""GreenCampus – Smart Campus Sustainability Monitoring & Analytics System
CHRIST (Deemed to be University) | Streamlit dashboard
Run:  streamlit run app.py
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

import data as D

st.set_page_config(page_title="GreenCampus", page_icon="🌱", layout="wide",
                   initial_sidebar_state="expanded")

# ------------------------------------------------------------------ design tokens (GREEN + WHITE)
C = dict(
    forest="#1B4332",   # deep green: lines, bars, headings
    deep="#0F2A1E",
    leaf="#52B788",     # fresh green
    sage="#FFFFFF",     # page background
    mint="#D8F3DC",     # light green tint
    pale="#F1F8F2",     # very light green
    amber="#D9951A", blue="#2F6DB5", coral="#B5523B",
    ink="#1B1F1C", mute="#5F6F65", card="#FFFFFF", line="#D3E2D6",
)
SERIES = ["#1B4332", "#52B788", "#95D5B2", "#D9951A", "#2F6DB5", "#B5523B"]
CFG = {"displayModeBar": False}

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Source+Serif+4:opsz,wght@8..60,500;8..60,600;8..60,700&family=Source+Sans+3:wght@400;500;600;700&display=swap');
html, body, [class*="css"], .stApp {{ font-family:'Source Sans 3', 'Segoe UI', sans-serif; color:{C['ink']}; }}
.stApp {{ background:#FFFFFF; }}
header[data-testid="stHeader"] {{ background:#FFFFFF; border-bottom:1px solid {C['line']}; }}
.block-container {{ padding-top:2.2rem; padding-bottom:3rem; max-width:1280px; }}
strong, b {{ color:{C['forest']}; }}

/* ---------- sidebar: solid green ---------- */
[data-testid="stSidebar"] {{ background:{C['forest']}; }}
[data-testid="stSidebar"] .block-container {{ padding-top:1.6rem; }}
.brand {{ font-family:'Source Serif 4', Georgia, serif; font-weight:700; font-size:1.55rem; color:#fff;
  line-height:1.1; padding-bottom:1rem; border-bottom:1px solid rgba(255,255,255,.25); margin-bottom:.8rem; }}
.brand small {{ display:block; font-family:'Source Sans 3', sans-serif; font-weight:500; font-size:.8rem;
  color:#B7DFC6; margin-top:.35rem; }}
[data-testid="stSidebar"] div[role="radiogroup"] {{ gap:.1rem; }}
[data-testid="stSidebar"] div[role="radiogroup"] label {{ padding:.5rem .75rem; border-radius:4px; width:100%; cursor:pointer; }}
[data-testid="stSidebar"] div[role="radiogroup"] label p {{ color:#CFE8D6; font-weight:500; font-size:1rem; }}
[data-testid="stSidebar"] div[role="radiogroup"] label:hover {{ background:rgba(255,255,255,.08); }}
[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {{ background:rgba(255,255,255,.14); box-shadow:inset 3px 0 0 #95D5B2; }}
[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) p {{ color:#fff; font-weight:700; }}
[data-testid="stExpander"] {{ background:#fff; border:none; border-radius:4px; }}
[data-testid="stExpander"] summary p {{ color:{C['forest']}; font-weight:700; }}
.side-note {{ border-left:3px solid #95D5B2; padding:.2rem 0 .2rem .8rem; color:#CFE8D6; font-size:.82rem; line-height:1.5; }}
.side-note b {{ display:block; color:#fff; font-size:.88rem; margin-bottom:.15rem; }}

/* ---------- headings ---------- */
.page-title {{ font-family:'Source Serif 4', Georgia, serif; font-size:2.2rem; font-weight:700; line-height:1.15;
  margin:0; color:{C['forest']}; }}
.page-sub {{ color:{C['mute']}; font-size:1rem; margin:.35rem 0 .2rem; }}
.stamp {{ text-align:right; color:{C['mute']}; font-size:.85rem; padding-top:.9rem; }}
.stamp::before {{ content:""; display:inline-block; width:8px; height:8px; border-radius:50%; background:{C['leaf']};
  margin-right:.45rem; }}
hr.rule {{ border:none; border-top:2px solid {C['forest']}; margin:.6rem 0 1.4rem; }}
.card-title {{ font-family:'Source Serif 4', Georgia, serif; font-weight:600; font-size:1.15rem; color:{C['forest']}; }}
.card-sub {{ color:{C['mute']}; font-size:.85rem; margin-bottom:.5rem; }}

/* ---------- panels: thin outline, no shadow ---------- */
div[class*="st-key-card-"] {{ background:#fff; border:1px solid {C['line']}; border-radius:6px; padding:1.1rem 1.3rem; }}
div[class*="st-key-card-dark-"] {{ background:{C['forest']}; border-color:{C['forest']}; color:#fff; }}
div[class*="st-key-card-dark-"] .card-title {{ color:#fff; }}
div[class*="st-key-card-dark-"] .card-sub {{ color:#B7DFC6; }}

/* ---------- figures ---------- */
.kpi {{ background:{C['pale']}; border-left:4px solid {C['leaf']}; border-radius:4px; padding:.9rem 1.1rem; height:100%; }}
.kpi.dark {{ background:{C['forest']}; border-left-color:#95D5B2; }}
.kpi-label {{ font-size:.88rem; color:{C['mute']}; font-weight:600; }}
.kpi.dark .kpi-label {{ color:#B7DFC6; }}
.kpi-value {{ font-family:'Source Serif 4', Georgia, serif; font-size:2.05rem; font-weight:700; margin:.2rem 0 .1rem;
  color:{C['forest']}; line-height:1.15; }}
.kpi.dark .kpi-value {{ color:#fff; }}
.kpi-value span {{ font-family:'Source Sans 3', sans-serif; font-size:.9rem; font-weight:500; color:{C['mute']}; margin-left:.3rem; }}
.kpi.dark .kpi-value span {{ color:#B7DFC6; }}
.kpi-note {{ font-size:.82rem; font-weight:600; }}
.good {{ color:#2D7A4F; }} .warn {{ color:#A8700C; }} .bad {{ color:{C['coral']}; }} .neutral {{ color:{C['mute']}; }}
.kpi.dark .good {{ color:#A9E5C0; }} .kpi.dark .warn {{ color:#F5D58A; }} .kpi.dark .neutral {{ color:#B7DFC6; }}

.chip {{ display:inline-block; padding:.1rem .5rem; border-radius:3px; font-size:.75rem; font-weight:700; }}
.chip.good {{ background:{C['mint']}; color:#1B4332; }}
.chip.warn {{ background:#FBEBC8; color:#7A5208; }}
.chip.bad {{ background:#F6DAD2; color:#8C3A27; }}

.goal {{ margin:.5rem 0 .9rem; }}
.goal-top {{ display:flex; justify-content:space-between; align-items:center; font-weight:600; font-size:.95rem; }}
.bar {{ height:8px; background:{C['mint']}; border-radius:2px; margin-top:.4rem; overflow:hidden; }}
.bar > div {{ height:100%; background:{C['forest']}; }}
.goal small {{ color:{C['mute']}; font-size:.8rem; }}

.stButton > button, .stDownloadButton > button {{ border-radius:4px; border:1px solid {C['forest']}; background:{C['forest']};
  color:#fff; font-weight:600; padding:.45rem 1.1rem; }}
.stButton > button:hover, .stDownloadButton > button:hover {{ background:#fff; color:{C['forest']}; border-color:{C['forest']}; }}
.stButton > button:hover p, .stDownloadButton > button:hover p {{ color:{C['forest']}; }}
.stButton > button p, .stDownloadButton > button p {{ color:#fff; }}
</style>
""", unsafe_allow_html=True)


# ------------------------------------------------------------------ helpers
_n = [0]


def card(dark: bool = False):
    _n[0] += 1
    return st.container(key=f"card-{'dark-' if dark else ''}{_n[0]}")


def title(t: str, sub: str = ""):
    st.markdown(f'<div class="card-title">{t}</div><div class="card-sub">{sub}</div>', unsafe_allow_html=True)


def page_header(t: str, sub: str):
    c1, c2 = st.columns([4, 1.3])
    c1.markdown(f'<h1 class="page-title">{t}</h1><p class="page-sub">{sub}</p>', unsafe_allow_html=True)
    c2.markdown(f'<div class="stamp">Updated {D.now_ist().strftime("%d %b %Y, %H:%M")} IST</div>', unsafe_allow_html=True)
    st.markdown('<hr class="rule">', unsafe_allow_html=True)


def kpi(label, value, unit="", note="", tone="good", dark=False):
    cls = "kpi dark" if dark else "kpi"
    return (f'<div class="{cls}"><div class="kpi-label">{label}</div>'
            f'<div class="kpi-value">{value}<span>{unit}</span></div>'
            f'<div class="kpi-note {tone}">{note}</div></div>')


def style(fig: go.Figure, h: int = 320, margin: dict | None = None) -> go.Figure:
    fig.update_layout(height=h, margin=margin or dict(l=12, r=12, t=44, b=12), paper_bgcolor="rgba(0,0,0,0)",
                      plot_bgcolor="rgba(0,0,0,0)", colorway=SERIES,
                      font=dict(family="Source Sans 3, Segoe UI, sans-serif", color=C["ink"], size=13),
                      legend=dict(orientation="h", yanchor="bottom", y=1.03, x=1, xanchor="right", itemsizing="constant", title=None), hovermode="x unified")
    fig.update_xaxes(showgrid=False, linecolor="#9DB5A4", title=None, tickfont=dict(color="#1B1F1C", size=13),
                     title_font=dict(color="#1B1F1C"), automargin=True)
    fig.update_yaxes(gridcolor="#DDE8DF", zeroline=False, title=None, tickfont=dict(color="#1B1F1C", size=13),
                     title_font=dict(color="#1B1F1C"), automargin=True)
    fig.update_layout(legend_font=dict(color="#1B1F1C", size=13))
    fig.update_annotations(font=dict(color="#1B1F1C", size=12))
    fig.update_layout(hoverlabel=dict(bgcolor="#FFFFFF", font_color=C["ink"], bordercolor=C["line"]))
    try:
        fig.update_layout(barcornerradius=2)
    except Exception:
        pass
    return fig


def show(fig: go.Figure, h: int = 320, margin: dict | None = None):
    style(fig, h, margin)
    try:
        st.plotly_chart(fig, width="stretch", config=CFG, theme=None)
    except Exception:
        st.plotly_chart(fig, use_container_width=True, config=CFG, theme=None)


def stacked(df, x, y, color, h=340):
    """Stacked bar chart with clean labels and readable axes."""
    fig = px.bar(df, x=x, y=y, color=color, color_discrete_sequence=SERIES)
    fig.update_traces(hovertemplate="<b>%{fullData.name}</b>: %{y:,.0f}<extra></extra>")
    fig.update_xaxes(tickformat="%d %b")
    show(fig, h)


def pct(a: float, b: float) -> float:
    return (a - b) / b * 100 if b else 0.0


def delta_note(p: float, lower_is_better=True, suffix="vs previous period"):
    good = (p <= 0) if lower_is_better else (p >= 0)
    arrow = "▼" if p < 0 else "▲"
    return f"{arrow} {abs(p):.1f}% {suffix}", ("good" if good else "bad")


# ------------------------------------------------------------------ data
now = D.now_ist()
hist, solar, waste = D.build_history(now.floor("h").strftime("%Y-%m-%d %H:%M"))
end = hist.ts.max()


def win(df: pd.DataFrame, n: int, offset: int = 0) -> pd.DataFrame:
    hi = end - pd.Timedelta(days=offset * n)
    lo = end - pd.Timedelta(days=(offset + 1) * n)
    return df[(df.ts > lo) & (df.ts <= hi)]


def wwin(n: int, offset: int = 0) -> pd.DataFrame:
    return waste.iloc[len(waste) - (offset + 1) * n: len(waste) - offset * n]


campus = hist.groupby("ts", as_index=False)[["energy_kwh", "water_kl"]].sum().merge(solar, on="ts")
campus["solar_used"] = np.minimum(campus.solar_kwh, campus.energy_kwh)
campus["grid_kwh"] = campus.energy_kwh - campus.solar_used


def anomalies() -> pd.DataFrame:
    out = []
    for metric, unit in [("energy_kwh", "kWh"), ("water_kl", "kL")]:
        d = hist.copy()
        d["hr"] = d.ts.dt.hour
        d["wk"] = d.ts.dt.dayofweek >= 5
        g = d.groupby(["building", "hr", "wk"])[metric]
        med = g.transform("median")
        mad = g.transform(lambda s: 1.4826 * (s - s.median()).abs().median()).clip(lower=1e-6)
        d["z"] = (d[metric] - med) / mad
        d["excess"] = d[metric] - med
        f = d[(d.z > 4) & (d.excess > 0.25 * med)].copy()
        f["date"] = f.ts.dt.date
        for (b, dt), x in f.groupby(["building", "date"]):
            out.append(dict(Date=dt, Building=b, Resource="Electricity" if metric == "energy_kwh" else "Water",
                            Hours=len(x), **{"Excess": round(x.excess.sum(), 1)}, Unit=unit,
                            Severity="High" if x.z.max() > 8 else "Medium"))
    cols = ["Date", "Building", "Resource", "Hours", "Excess", "Unit", "Severity"]
    return pd.DataFrame(out, columns=cols).sort_values("Date", ascending=False).reset_index(drop=True)


@st.cache_data(show_spinner=False)
def cached_anomalies(key: str) -> pd.DataFrame:
    return anomalies()


def green_score() -> dict:
    base, last = hist[hist.ts <= hist.ts.min() + pd.Timedelta(days=14)], win(hist, 7)
    e_red = -pct(last.energy_kwh.sum() / 7, base.energy_kwh.sum() / 14)
    w_red = -pct(last.water_kl.sum() / 7, base.water_kl.sum() / 14)
    s_share = win(solar, 7).solar_kwh.sum() / max(last.energy_kwh.sum(), 1) * 100
    seg = wwin(7).segregation_pct.mean()
    comp = dict(energy=(e_red, 15), solar=(s_share, 30), water=(w_red, 10), waste=(seg, 90))
    score = sum(w * np.clip(v / t, 0, 1) * 100 for (v, t), w in zip(comp.values(), [.30, .25, .20, .25]))
    return dict(score=score, comp=comp)


# ------------------------------------------------------------------ sidebar
with st.sidebar:
    st.markdown('<div class="brand">GreenCampus<small>CHRIST University, Bengaluru</small></div>', unsafe_allow_html=True)
    st.write("")
    PAGES = ["Overview", "Energy", "Water", "Waste", "Carbon footprint", "Air & solar", "Insights & forecast", "Reports"]
    page = st.radio("Menu", PAGES, label_visibility="collapsed")
    st.write("")
    with st.expander("Settings", expanded=False):
        live_on = st.toggle("Live updates (every 3 s)", value=True)
        days = st.select_slider("Analysis window (days)", options=[7, 14, 30], value=7)
        tariff = st.number_input("Electricity tariff (₹/kWh)", 4.0, 15.0, 8.0, 0.5)
        ef = st.number_input("Grid emission factor (kg CO₂/kWh)", 0.4, 1.0, 0.71, 0.01,
                             help="India grid average, approx. 0.7 kg CO₂ per kWh. Adjust to the latest CEA value.")
        pop = st.number_input("Daily campus population", 1000, 30000, 9000, 500)
    st.write("")
    st.markdown('<div class="side-note"><b>Data sources</b>Weather, solar radiation and air quality are live '
                'from Open-Meteo. Meter, water and waste readings are simulated IoT feeds that can be swapped '
                'for real campus data.</div>', unsafe_allow_html=True)

cur, prv = win(hist, days), win(hist, days, 1)
e_cur, e_prv = cur.energy_kwh.sum(), prv.energy_kwh.sum()
w_cur, w_prv = cur.water_kl.sum(), prv.water_kl.sum()
sol_cur = win(solar, days).solar_kwh.sum()
cam_cur = win(campus, days)
GS = green_score()
weather, air = D.fetch_weather(), D.fetch_air()


# ------------------------------------------------------------------ live panel
if "buf" not in st.session_state:
    t0 = D.now_ist()
    st.session_state.buf = [D.live_point(t0 - pd.Timedelta(seconds=3 * (40 - i)),
                                         weather["current"].get("shortwave_radiation")) for i in range(40)]


def live_panel():
    buf = st.session_state.buf
    if live_on or len(buf) < 2:
        buf.append(D.live_point(D.now_ist(), weather["current"].get("shortwave_radiation")))
        del buf[:-60]
    p = buf[-1]
    peak_ratio = p["load"] / D.SANCTIONED_DEMAND_KW
    note, tone = (("Peak usage detected", "warn") if peak_ratio > 0.8 else ("Within sanctioned demand", "good"))
    cols = st.columns(4)
    cols[0].markdown(kpi("Current consumption", f'{p["load"]:.0f}', "kW", note, tone), unsafe_allow_html=True)
    cols[1].markdown(kpi("Solar generation", f'{p["solar"]:.0f}', "kW",
                         f'{min(p["solar"] / max(p["load"], 1) * 100, 100):.0f}% of current load', "good"),
                     unsafe_allow_html=True)
    cols[2].markdown(kpi("Battery storage", f'{p["battery"]:.0f}', "%",
                         "Charging" if 6 <= p["ts"].hour < 14 else "Discharging", "good"), unsafe_allow_html=True)
    cols[3].markdown(kpi("Water flow", f'{p["water_lpm"]:.0f}', "L/min", "Campus mains, all blocks", "neutral"),
                     unsafe_allow_html=True)
    df = pd.DataFrame(buf)
    fig = go.Figure()
    fig.add_scatter(x=df.ts, y=df.solar, name="Solar", mode="lines", fill="tozeroy",
                    line=dict(color=C["amber"], width=2), fillcolor="rgba(217,149,26,.15)")
    fig.add_scatter(x=df.ts, y=df.load, name="Campus load", mode="lines", line=dict(color=C["forest"], width=3))
    fig.add_hline(y=D.SANCTIONED_DEMAND_KW, line_dash="dot", line_color=C["coral"],
                  annotation_text="Sanctioned demand (420 kW)", annotation_position="bottom right")
    fig.update_yaxes(range=[0, max(D.SANCTIONED_DEMAND_KW * 1.08, df.load.max() * 1.1)])
    show(fig, 260)


# ------------------------------------------------------------------ pages
def page_overview():
    page_header("Campus dashboard", "Monitor and optimise CHRIST University's energy, water, waste and carbon in real time.")
    p_e, p_w = pct(e_cur, e_prv), pct(w_cur, w_prv)
    c = st.columns(4)
    n1, t1 = delta_note(p_e)
    c[0].markdown(kpi("Electricity used", f"{e_cur/1000:,.1f}", "MWh", n1, t1, dark=True), unsafe_allow_html=True)
    share = min(sol_cur / max(e_cur, 1) * 100, 100)
    c[1].markdown(kpi("Solar share", f"{share:.0f}", "%", "Target 30%", "good" if share >= 30 else "warn"), unsafe_allow_html=True)
    n3, t3 = delta_note(p_w)
    c[2].markdown(kpi("Water used", f"{w_cur:,.0f}", "kL", n3, t3), unsafe_allow_html=True)
    seg = wwin(days).segregation_pct.mean()
    c[3].markdown(kpi("Waste segregated", f"{seg:.0f}", "%", "Target 90%", "good" if seg >= 90 else "warn"), unsafe_allow_html=True)
    st.write("")
    with card():
        title("Live campus pulse", "Load and solar generation in kW, refreshed every few seconds")
        frag = st.fragment(run_every=3 if live_on else None)(live_panel)
        frag()
    st.write("")
    a, b = st.columns([1, 2])
    with a, card():
        title("Green score", "Weighted: energy 30 · solar 25 · waste 25 · water 20")
        s = GS["score"]
        fig = go.Figure(go.Pie(values=[s, 100 - s], hole=0.76, sort=False, direction="clockwise",
                               marker=dict(colors=[C["forest"], C["mint"]]), textinfo="none", hoverinfo="skip"))
        fig.update_layout(showlegend=False, annotations=[dict(text=f"<b>{s:.0f}</b><br><span style='font-size:12px'>out of 100</span>",
                                                              showarrow=False, font=dict(size=34))])
        show(fig, 230)
        e_red = GS["comp"]["energy"][0]
        st.caption(f"Electricity use is down {e_red:.1f}% since the first two weeks of the data.")
    with b, card():
        title("Daily electricity", "Last 7 days, kWh (dark bars are weekdays)")
        d = hist[hist.ts > end - pd.Timedelta(days=7)].groupby(hist.ts.dt.floor("D")).energy_kwh.sum().reset_index()
        d["day"] = d.ts.dt.strftime("%a")
        d["col"] = np.where(d.ts.dt.dayofweek >= 5, "#B7DFC6", C["forest"])
        fig = go.Figure(go.Bar(x=d.day, y=d.energy_kwh, marker_color=d.col, hovertemplate="%{y:,.0f} kWh<extra></extra>"))
        show(fig, 260)
    st.write("")
    a, b = st.columns([1.6, 1])
    with a, card():
        title("Building leaderboard", f"Electricity use, last {days} days")
        d = cur.groupby("building").energy_kwh.sum().sort_values().reset_index()
        fig = go.Figure(go.Bar(y=d.building, x=d.energy_kwh, orientation="h", marker_color=C["leaf"],
                               text=[f"{v/1000:.1f} MWh" for v in d.energy_kwh], textposition="outside", cliponaxis=False))
        fig.update_layout(hovermode="closest")
        fig.update_xaxes(range=[0, d.energy_kwh.max() * 1.25], showticklabels=False, showgrid=False)
        fig.update_yaxes(ticksuffix="   ")
        show(fig, 300, dict(l=12, r=24, t=10, b=12))
    with b, card(dark=True):
        avoided = cam_cur.solar_used.sum() * ef / 1000
        title("Carbon offset tracker", f"Avoided by rooftop solar, last {days} days")
        st.markdown(f"""<div style="display:flex;gap:2rem;margin:1.2rem 0 1.4rem">
<div><div class="card-sub">CO₂ AVOIDED</div><div style="font-family:'Source Serif 4',Georgia,serif;font-size:2.3rem;font-weight:700;color:#fff">{avoided:.1f}<span style="font-size:.95rem;color:#B7DFC6"> tonnes</span></div></div>
<div><div class="card-sub">TREE EQUIVALENT</div><div style="font-family:'Source Serif 4',Georgia,serif;font-size:2.3rem;font-weight:700;color:#fff">{avoided*1000/21:,.0f}<span style="font-size:.95rem;color:#B7DFC6"> trees/yr</span></div></div></div>
<div class="card-sub">One mature tree absorbs about 21 kg of CO₂ a year.</div>""", unsafe_allow_html=True)


def page_energy():
    page_header("Energy", "Where the campus uses electricity, and when.")
    sel = st.multiselect("Buildings", list(D.BUILDINGS), default=list(D.BUILDINGS))
    if not sel:
        st.info("Select at least one building above to see its electricity use.")
        return
    d = cur[cur.building.isin(sel)]
    pv = prv[prv.building.isin(sel)]
    hourly = d.groupby("ts").energy_kwh.sum()
    c = st.columns(4)
    n, t = delta_note(pct(d.energy_kwh.sum(), pv.energy_kwh.sum()))
    c[0].markdown(kpi("Energy used", f"{d.energy_kwh.sum()/1000:,.1f}", "MWh", n, t, dark=True), unsafe_allow_html=True)
    c[1].markdown(kpi("Cost", f"₹{d.energy_kwh.sum()*tariff/1e5:,.2f}", "lakh", f"at ₹{tariff:.1f}/kWh", "neutral"), unsafe_allow_html=True)
    c[2].markdown(kpi("Peak demand", f"{hourly.max():.0f}", "kW", f"on {hourly.idxmax():%d %b, %H:%M}", "warn"), unsafe_allow_html=True)
    c[3].markdown(kpi("Load factor", f"{hourly.mean()/hourly.max()*100:.0f}", "%", "Average ÷ peak. Higher is steadier.", "neutral"), unsafe_allow_html=True)
    st.write("")
    a, b = st.columns(2)
    with a, card():
        title("Daily use by building", "kWh per day")
        x = d.groupby([d.ts.dt.floor("D"), "building"]).energy_kwh.sum().reset_index()
        stacked(x, "ts", "energy_kwh", "building")
    with b, card():
        title("Hour-by-hour heatmap", "Campus kWh. Dark cells are the busiest hours.")
        hm = hourly.reset_index()
        hm["date"], hm["hour"] = hm.ts.dt.strftime("%d %b"), hm.ts.dt.hour
        z = hm.pivot(index="date", columns="hour", values="energy_kwh").reindex(hm.date.unique())
        fig = go.Figure(go.Heatmap(z=z.values, x=z.columns, y=z.index, colorscale=[[0, "#F1F8F2"], [1, C["forest"]]],
                                   hovertemplate="%{y}, %{x}:00 → %{z:.0f} kWh<extra></extra>", colorbar=dict(thickness=10)))
        fig.update_layout(hovermode="closest")
        fig.update_yaxes(autorange="reversed")
        show(fig, 340)
    st.write("")
    with card():
        title("Building summary", f"Last {days} days vs the {days} days before")
        s = d.groupby("building").energy_kwh.sum().rename("kWh").to_frame()
        s["Share %"] = s.kWh / s.kWh.sum() * 100
        s["Change %"] = [pct(v, pv[pv.building == i].energy_kwh.sum()) for i, v in s.kWh.items()]
        s["Cost (₹)"] = s.kWh * tariff
        st.dataframe(s.round(1).sort_values("kWh", ascending=False), width="stretch")


def page_water():
    page_header("Water", "Consumption, per-person use and leak watch.")
    p = pct(w_cur, w_prv)
    per = w_cur * 1000 / days / pop
    night = cam_cur[cam_cur.ts.dt.hour.between(1, 4)].water_kl.mean()
    day_flow = cam_cur[cam_cur.ts.dt.hour.between(10, 16)].water_kl.mean()
    c = st.columns(4)
    n, t = delta_note(p)
    c[0].markdown(kpi("Water used", f"{w_cur:,.0f}", "kL", n, t, dark=True), unsafe_allow_html=True)
    c[1].markdown(kpi("Per person per day", f"{per:.0f}", "L", f"based on {pop:,} people", "neutral"), unsafe_allow_html=True)
    c[2].markdown(kpi("Night flow (1–4 am)", f"{night:.1f}", "kL/h", f"{night/day_flow*100:.0f}% of daytime flow", "good" if night/day_flow < .45 else "warn"), unsafe_allow_html=True)
    leaks = cached_anomalies(end.strftime("%Y%m%d%H"))
    nl = int(((leaks.Resource == "Water") & (pd.to_datetime(leaks.Date) > end - pd.Timedelta(days=days))).sum())
    c[3].markdown(kpi("Possible leaks", f"{nl}", "events", "Unusual overnight or peak flows", "bad" if nl else "good"), unsafe_allow_html=True)
    st.write("")
    a, b = st.columns([1.5, 1])
    with a, card():
        title("Daily water use by building", "kL per day")
        x = cur.groupby([cur.ts.dt.floor("D"), "building"]).water_kl.sum().reset_index()
        stacked(x, "ts", "water_kl", "building")
    with b, card():
        title("A typical day", "Average kL per hour. A high night line suggests a leak.")
        x = cam_cur.groupby(cam_cur.ts.dt.hour).water_kl.mean().reset_index()
        fig = go.Figure(go.Scatter(x=x.ts, y=x.water_kl, mode="lines", fill="tozeroy", line=dict(color=C["blue"], width=3),
                                   fillcolor="rgba(47,109,181,.12)"))
        fig.update_xaxes(title="Hour of day")
        show(fig, 340)
    st.write("")
    with card():
        title("Water leak and overuse events", "Detected automatically from each building's normal hourly pattern")
        lk = leaks[leaks.Resource == "Water"]
        if lk.empty:
            st.success("No unusual water use detected.")
        else:
            st.dataframe(lk, hide_index=True, width="stretch")


def page_waste():
    page_header("Waste", "How much we generate, how well we sort it, and how much avoids landfill.")
    w, wp = wwin(days), wwin(days, 1)
    c = st.columns(4)
    n, t = delta_note(pct(w.total.sum(), wp.total.sum()))
    c[0].markdown(kpi("Waste generated", f"{w.total.sum()/1000:.2f}", "tonnes", n, t, dark=True), unsafe_allow_html=True)
    sg = w.segregation_pct.mean()
    c[1].markdown(kpi("Segregated at source", f"{sg:.0f}", "%", "Target 90%", "good" if sg >= 90 else "warn"), unsafe_allow_html=True)
    dv = (w.composted.sum() + w.recycled.sum()) / w.total.sum() * 100
    c[2].markdown(kpi("Diverted from landfill", f"{dv:.0f}", "%", "Composted or recycled", "good" if dv > 70 else "warn"), unsafe_allow_html=True)
    c[3].markdown(kpi("E-waste", f"{w.ewaste.sum():.0f}", "kg", "Send to an authorised recycler", "neutral"), unsafe_allow_html=True)
    st.write("")
    a, b = st.columns([1.6, 1])
    with a, card():
        title("Daily waste by type", "kg per day")
        x = w.melt(id_vars="ts", value_vars=["wet", "dry", "plastic", "garden", "ewaste"], var_name="Type", value_name="kg")
        stacked(x, "ts", "kg", "Type")
    with b, card():
        title("What we throw away", f"Share by type, last {days} days")
        s = w[["wet", "dry", "plastic", "garden", "ewaste"]].sum()
        fig = go.Figure(go.Pie(labels=s.index, values=s.values, hole=0.62, marker=dict(colors=SERIES), textinfo="percent"))
        fig.update_layout(hovermode="closest")
        show(fig, 340)
    st.write("")
    with card():
        title("Segregation rate over time", "Share of waste correctly sorted at source")
        fig = go.Figure(go.Scatter(x=waste.ts, y=waste.segregation_pct, mode="lines", line=dict(color=C["forest"], width=3)))
        fig.add_hline(y=90, line_dash="dot", line_color=C["amber"], annotation_text="Target 90%")
        fig.update_yaxes(range=[60, 100], ticksuffix="%")
        show(fig, 280)


def page_carbon():
    page_header("Carbon footprint", "Scope 2 emissions from purchased electricity, and what rooftop solar avoids.")
    grid_t = cam_cur.grid_kwh.sum() * ef / 1000
    avoided = cam_cur.solar_used.sum() * ef / 1000
    gross = cam_cur.energy_kwh.sum() * ef / 1000
    prev_grid = win(campus, days, 1).grid_kwh.sum() * ef / 1000
    c = st.columns(4)
    n, t = delta_note(pct(grid_t, prev_grid))
    c[0].markdown(kpi("Net emissions", f"{grid_t:.1f}", "tCO₂", n, t, dark=True), unsafe_allow_html=True)
    c[1].markdown(kpi("Avoided by solar", f"{avoided:.1f}", "tCO₂", f"{avoided/gross*100:.0f}% of gross emissions", "good"), unsafe_allow_html=True)
    c[2].markdown(kpi("Per person per day", f"{grid_t*1000/days/pop:.2f}", "kg CO₂", f"based on {pop:,} people", "neutral"), unsafe_allow_html=True)
    c[3].markdown(kpi("Trees needed to offset", f"{grid_t*1000/21:,.0f}", "trees/yr", "At 21 kg CO₂ per tree per year", "neutral"), unsafe_allow_html=True)
    st.write("")
    a, b = st.columns([1.6, 1])
    with a, card():
        title("Emissions per day", "tonnes of CO₂")
        x = cam_cur.groupby(cam_cur.ts.dt.floor("D")).agg(grid=("grid_kwh", "sum"), sol=("solar_used", "sum")).reset_index()
        fig = go.Figure()
        fig.add_bar(x=x.ts, y=x.grid * ef / 1000, name="From grid", marker_color=C["forest"])
        fig.add_bar(x=x.ts, y=x.sol * ef / 1000, name="Avoided by solar", marker_color=C["amber"])
        fig.update_layout(barmode="stack")
        show(fig, 330)
    with b, card():
        title("Emissions by building", "Share of gross electricity emissions")
        s = cur.groupby("building").energy_kwh.sum() * ef / 1000
        fig = go.Figure(go.Pie(labels=s.index, values=s.values, hole=0.62, marker=dict(colors=SERIES), textinfo="percent"))
        fig.update_layout(hovermode="closest")
        show(fig, 330)
    st.caption("Method: emissions = grid electricity (kWh) × emission factor. Solar used on campus is subtracted from grid draw.")


def page_air():
    page_header("Air & solar", "Live weather and air quality for the campus, and what it means for solar output.")
    cw, ca = weather["current"], air["current"]
    lab, tone = D.aqi_label(ca["us_aqi"])
    c = st.columns(4)
    c[0].markdown(kpi("Temperature", f'{cw["temperature_2m"]:.0f}', "°C", f'Humidity {cw["relative_humidity_2m"]:.0f}%', "neutral", dark=True), unsafe_allow_html=True)
    c[1].markdown(kpi("Sunlight now", f'{cw["shortwave_radiation"]:.0f}', "W/m²", f'Cloud cover {cw["cloud_cover"]:.0f}%', "neutral"), unsafe_allow_html=True)
    c[2].markdown(kpi("Air quality (US AQI)", f'{ca["us_aqi"]:.0f}', "", lab, tone), unsafe_allow_html=True)
    c[3].markdown(kpi("PM2.5", f'{ca["pm2_5"]:.0f}', "µg/m³", f'PM10 {ca["pm10"]:.0f} µg/m³', "neutral"), unsafe_allow_html=True)
    if not (weather["ok"] and air["ok"]):
        st.warning("Live weather could not be reached, so sample values are shown. Check the internet connection and reload.")
    st.write("")
    a, b = st.columns(2)
    with a, card():
        title("Forecast solar output", "Next 24 hours, kW, from the Open-Meteo sunlight forecast")
        h = weather["hourly"]
        h = h[(h.time >= now.floor("h")) & (h.time < now.floor("h") + pd.Timedelta(hours=24))].copy()
        h["kw"] = D.SOLAR_CAPACITY_KW * 0.82 * h.shortwave_radiation.clip(lower=0) / 1000
        fig = go.Figure(go.Scatter(x=h.time, y=h.kw, mode="lines", fill="tozeroy", line=dict(color=C["amber"], width=3),
                                   fillcolor="rgba(217,149,26,.2)"))
        show(fig, 300)
        if h.kw.max() > 0:
            top = h.nlargest(4, "kw").time.sort_values()
            st.markdown(f"**Best window for heavy loads** (water pumps, EV charging, lab equipment): "
                        f"{top.iloc[0]:%H:%M}–{(top.iloc[-1] + pd.Timedelta(hours=1)):%H:%M}. "
                        f"Expected solar generation: **{h.kw.sum():,.0f} kWh**.")
    with b, card():
        title("PM2.5 at campus", "Past 24 hours and the rest of today, µg/m³")
        h = air["hourly"]
        fig = go.Figure(go.Scatter(x=h.time, y=h.pm2_5, mode="lines", line=dict(color=C["coral"], width=3)))
        fig.add_hline(y=35, line_dash="dot", line_color=C["amber"], annotation_text="Moderate above 35")
        show(fig, 300)
        st.caption("Air quality: Open-Meteo Air Quality API (CAMS model). Solar: Open-Meteo Weather API.")


def page_insights():
    page_header("Insights & forecast", "What is likely to happen next, what looks wrong, and what to do about it.")
    daily = campus.groupby(campus.ts.dt.floor("D")).energy_kwh.sum()
    daily = daily.iloc[:-1] if end.hour < 23 else daily           # drop today's partial day
    dow = daily.groupby(daily.index.dayofweek).mean() / daily.mean()
    ds = daily / daily.index.dayofweek.map(dow).values
    y = ds.iloc[-28:]
    k = np.arange(len(y))
    m, b0 = np.polyfit(k, y.values, 1)
    resid = y.values - (m * k + b0)
    sd = resid.std()
    fidx = pd.date_range(y.index[-1] + pd.Timedelta(days=1), periods=14)
    fk = np.arange(len(y), len(y) + 14)
    f = (m * fk + b0) * fidx.dayofweek.map(dow).values
    band = 1.96 * sd * fidx.dayofweek.map(dow).values
    a, bcol = st.columns([1.7, 1])
    with a, card():
        title("14-day electricity forecast", "Trend and weekday pattern, with a 95% range")
        fig = go.Figure()
        fig.add_scatter(x=daily.index[-28:], y=daily.iloc[-28:], name="Actual", line=dict(color=C["forest"], width=3))
        fig.add_scatter(x=fidx, y=f + band, line=dict(width=0), showlegend=False, hoverinfo="skip")
        fig.add_scatter(x=fidx, y=f - band, line=dict(width=0), fill="tonexty", fillcolor="rgba(82,183,136,.25)", showlegend=False, hoverinfo="skip")
        fig.add_scatter(x=fidx, y=f, name="Forecast", line=dict(color=C["leaf"], width=3, dash="dash"))
        show(fig, 320)
    with bcol, card():
        title("Forecast summary", "If the current trend continues")
        st.markdown(kpi("Next 14 days", f"{f.sum()/1000:,.1f}", "MWh", f"≈ ₹{f.sum()*tariff/1e5:,.1f} lakh · {f.sum()*ef/1000:,.0f} tCO₂ before solar", "neutral"), unsafe_allow_html=True)
        st.write("")
        slope = m / y.mean() * 100
        st.markdown(kpi("Daily trend", f"{slope:+.2f}", "% per day", "Falling use is good news" if slope < 0 else "Use is creeping up", "good" if slope < 0 else "bad"), unsafe_allow_html=True)
    st.write("")
    a, b = st.columns([1.3, 1])
    with a, card():
        title("What-if simulator", "Try a measure and see the yearly impact")
        s1, s2, s3 = st.columns(3)
        ac = s1.slider("Raise AC set-point (°C)", 0, 3, 1, help="About 6% AC saving per °C")
        led = s2.slider("LED retrofit coverage (%)", 0, 100, 40)
        pv = s3.slider("Add solar (kW)", 0, 300, 100, 25)
        daily_kwh = daily.iloc[-14:].mean()
        s_ac = daily_kwh * 0.35 * 0.06 * ac          # AC assumed 35% of load
        s_led = daily_kwh * 0.12 * 0.55 * led / 100  # lighting 12% of load, LED saves 55%
        s_pv = pv * 0.82 * 5.3                        # kWh per kW per day, Bengaluru
        tot = (s_ac + s_led + s_pv) * 365
        r = st.columns(3)
        r[0].markdown(kpi("Energy saved", f"{tot/1000:,.0f}", "MWh/yr", f"{(s_ac+s_led+s_pv)/daily_kwh*100:.1f}% of daily use", "good"), unsafe_allow_html=True)
        r[1].markdown(kpi("Money saved", f"₹{tot*tariff/1e5:,.1f}", "lakh/yr", f"at ₹{tariff:.1f}/kWh", "good"), unsafe_allow_html=True)
        r[2].markdown(kpi("CO₂ avoided", f"{tot*ef/1000:,.0f}", "t/yr", f"≈ {tot*ef/21:,.0f} trees", "good"), unsafe_allow_html=True)
        st.caption("Assumptions: AC is 35% of load, lighting 12%, LED saves 55%, 5.3 kWh/kW/day solar yield.")
    with b, card():
        title("Goal progress", "Where we stand against sustainability targets")
        rows = [("Cut electricity use", *GS["comp"]["energy"], "%"), ("Solar share of demand", *GS["comp"]["solar"], "%"),
                ("Cut water use", *GS["comp"]["water"], "%"), ("Waste segregation", *GS["comp"]["waste"], "%")]
        for name, v, t, u in rows:
            frac = float(np.clip(v / t, 0, 1))
            chip = ("good", "On track") if frac >= .75 else (("warn", "Needs review") if frac >= .4 else ("bad", "Behind"))
            st.markdown(f'<div class="goal"><div class="goal-top"><span>{name}</span><span class="chip {chip[0]}">{chip[1]}</span></div>'
                        f'<div class="bar"><div style="width:{frac*100:.0f}%"></div></div><small>{v:.1f}{u} of {t}{u} target</small></div>',
                        unsafe_allow_html=True)
    st.write("")
    with card():
        title("Alerts", "Hours when a building used far more than its normal pattern for that hour and day type")
        an = cached_anomalies(end.strftime("%Y%m%d%H"))
        if an.empty:
            st.success("No anomalies found.")
        else:
            st.dataframe(an, hide_index=True, width="stretch")
            st.caption("Method: robust z-score (median and MAD) per building, hour and weekday/weekend. Flagged when z > 4.")


def page_reports():
    page_header("Reports", "Download data and a one-page summary for sustainability audits.")
    daily = campus.groupby(campus.ts.dt.floor("D")).agg(electricity_kwh=("energy_kwh", "sum"), water_kl=("water_kl", "sum"),
                                                          solar_kwh=("solar_kwh", "sum"), grid_kwh=("grid_kwh", "sum")).reset_index()
    daily["co2_tonnes"] = daily.grid_kwh * ef / 1000
    daily = daily.merge(waste[["ts", "total", "segregation_pct", "diverted_pct"]].rename(columns={"total": "waste_kg"}), on="ts", how="left").round(2)
    summary = f"""GreenCampus summary, last {days} days (to {end:%d %b %Y})
Electricity: {e_cur/1000:,.1f} MWh ({pct(e_cur, e_prv):+.1f}% vs previous period), cost about Rs {e_cur*tariff/1e5:,.2f} lakh
Solar share: {sol_cur/max(e_cur,1)*100:.0f}% of demand
Water: {w_cur:,.0f} kL ({pct(w_cur, w_prv):+.1f}% vs previous period)
Net CO2 from grid electricity: {cam_cur.grid_kwh.sum()*ef/1000:.1f} t (factor {ef} kg/kWh)
Waste segregation: {wwin(days).segregation_pct.mean():.0f}%
Green score: {GS['score']:.0f} / 100"""
    a, b = st.columns([1.2, 1])
    with a, card():
        title("Summary", "Copy into an audit report")
        st.code(summary, language=None)
    with b, card():
        title("Downloads", "CSV files for Excel or further analysis")
        st.download_button("Daily summary (CSV)", daily.to_csv(index=False).encode(), "greencampus_daily.csv", "text/csv")
        st.write("")
        st.download_button("Hourly by building (CSV)", hist.round(3).to_csv(index=False).encode(), "greencampus_hourly.csv", "text/csv")
        st.write("")
        st.download_button("Alerts (CSV)", cached_anomalies(end.strftime("%Y%m%d%H")).to_csv(index=False).encode(), "greencampus_alerts.csv", "text/csv")
    st.write("")
    with card():
        title("Daily data", "Campus totals")
        st.dataframe(daily.sort_values("ts", ascending=False), hide_index=True, width="stretch")


{"Overview": page_overview, "Energy": page_energy, "Water": page_water, "Waste": page_waste,
 "Carbon footprint": page_carbon, "Air & solar": page_air, "Insights & forecast": page_insights,
 "Reports": page_reports}[page]()