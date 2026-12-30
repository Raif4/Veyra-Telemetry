
import csv
from pathlib import Path
from html import escape
from datetime import datetime

import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import streamlit as st

# ---------------- CONFIGURATION ----------------
CSV_FILE = Path(__file__).parent / "sensor_readings.csv"
TEMP_LIMIT = 70
VIBRATION_LIMIT = 5

st.set_page_config(
    page_title="VEYRA SYSTEMS | Telemetry",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------- WORKSPACE APPEARANCE ----------------
with st.sidebar:
    st.markdown('<div class="brand"><span class="brand-mark">V</span><span>VEYRA<span class="brand-sub">SYSTEMS</span></span></div>', unsafe_allow_html=True)
    st.caption("Intelligence in every signal.")
    st.divider()
    st.markdown("#### Workspace")
    view = st.radio("Navigate", ["Overview", "Sensor analytics", "Alert center", "Data explorer"], label_visibility="collapsed")
    st.divider()
    st.markdown("#### Filters")
    sensor_choice = st.selectbox("Primary sensor", ["All sensors", "Temperature", "Vibration", "Current"])
    status_choice = st.selectbox("Machine status", ["All readings", "Alerts only", "Normal only"])
    st.markdown("#### Dashboard preferences")
    theme = st.selectbox("Appearance", ["Midnight", "Dark", "Light"])
    interval = st.selectbox("Refresh interval", ["Off", "5 seconds", "15 seconds", "30 seconds", "60 seconds"], index=2)
    time_choice = st.selectbox("Time window", ["All available", "Last 5 readings", "Last 10 readings", "Last 25 readings"])
    show_events = st.checkbox("Show recent events", value=True)
    st.divider()
    st.caption("Demo thresholds · 70 °C / 5 mm/s")
    if st.button("Refresh sensor data", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

palettes = {
    "Midnight": ("#0B111A", "#101722", "#172331", "#E6F1FC", "#8292A6", "#273648", "#A9D7FF"),
    "Dark": ("#15171B", "#202329", "#292D34", "#EDF2F7", "#A3ADBA", "#39414C", "#A9D7FF"),
    "Light": ("#F2F6FA", "#FFFFFF", "#E8F0F7", "#18283A", "#526479", "#CBD8E5", "#245B8B"),
}
bg, surface, raised, ink, muted, border, accent = palettes[theme]
st.markdown(f"""
<style>
:root {{ --bg:{bg}; --surface:{surface}; --raised:{raised}; --ink:{ink}; --muted:{muted}; --line:{border}; --ice:{accent}; --green:#80E1A9; }}
.stApp, [data-testid="stHeader"] {{ background:var(--bg); color:var(--ink); }}
html, body, [class*="st-"] {{ font-family: "Segoe UI", Arial, sans-serif; }}
[data-testid="stSidebar"] {{ background:var(--surface); border-right:1px solid var(--line); }}
[data-testid="stSidebar"] .stRadio label {{ border-radius:8px; padding:5px 8px; }}
[data-testid="stSidebar"] .stRadio label:has(input:checked) {{ background:var(--raised); color:var(--ice); }}
.block-container {{ max-width:1500px; padding-top:2rem; padding-bottom:2.5rem; }}
.brand {{ display:flex; align-items:center; gap:12px; color:var(--ink); font-size:1.55rem; font-weight:800; letter-spacing:.12em; line-height:1; }}
.brand-mark {{ display:grid; place-items:center; width:42px; height:42px; border:1px solid var(--ice); border-radius:10px; color:var(--ice); background:var(--raised); font-weight:800; }}
.brand-sub {{ display:block; font-size:.62rem; letter-spacing:.32em; margin-top:5px; color:var(--muted); }}
.hero {{ border:1px solid var(--line); border-radius:18px; padding:26px 30px; background:linear-gradient(115deg,var(--surface),var(--raised)); margin-bottom:16px; position:relative; overflow:hidden; }}
.hero:before {{ content:""; position:absolute; top:0; left:0; width:100%; height:2px; background:linear-gradient(90deg,var(--ice),transparent 75%); }}
.eyebrow,.small-label {{ color:var(--ice); text-transform:uppercase; letter-spacing:.16em; font-size:.7rem; font-weight:700; }}
.hero-title {{ color:var(--ink); font-size:clamp(1.7rem,3vw,2.6rem); font-weight:750; letter-spacing:-.045em; margin:6px 0; line-height:1.15; }}
.hero-sub,.kpi-foot {{ color:var(--muted); font-size:.88rem; }}
.pill,.status-ok,.status-warn,.status-bad {{ border:1px solid var(--line); border-radius:9px; padding:8px 12px; font-size:.75rem; font-weight:700; letter-spacing:.04em; }}
.pill,.status-ok {{ color:#80E1A9; background:#163328; }}
.status-warn {{ color:#FBC66D; background:#392B18; }}
.status-bad {{ color:#FF9CAB; background:#3B2029; }}
.dot {{ display:inline-block; width:8px; height:8px; border-radius:50%; background:#80E1A9; margin-right:5px; }}
.kpi,.panel,[data-testid="stMetric"] {{ background:var(--surface); border:1px solid var(--line); border-radius:14px; padding:17px 19px; }}
.kpi {{ min-height:130px; }}
.kpi-top {{ display:flex; justify-content:space-between; align-items:center; color:var(--muted); font-size:.72rem; font-weight:700; letter-spacing:.08em; }}
.kpi-icon {{ display:grid; place-items:center; width:30px; height:30px; border-radius:8px; background:var(--raised); font-size:1rem; }}
.kpi-value {{ color:var(--ink); font-size:1.9rem; font-weight:700; letter-spacing:-.045em; margin-top:8px; line-height:1.2; }}
.kpi-foot {{ margin-top:7px; font-size:.75rem; }}
.section-head {{ display:flex; align-items:center; gap:10px; margin:1.15rem 0 .65rem; color:var(--ink); font-size:1.1rem; font-weight:700; letter-spacing:-.02em; }}
.section-mark {{ width:3px; height:18px; border-radius:4px; background:var(--ice); }}
.alert-row {{ background:var(--surface); border:1px solid var(--line); border-left:3px solid #E8B35D; border-radius:10px; padding:12px 15px; margin-bottom:8px; color:var(--ink); }}
.alert-critical {{ border-left-color:#F07889; }}
.alert-ok {{ border-left-color:#80E1A9; }}
.stButton button,.stDownloadButton button {{ background:var(--raised); border:1px solid var(--line); color:var(--ink); border-radius:9px; font-weight:600; }}
.stButton button:hover,.stDownloadButton button:hover {{ border-color:var(--ice); color:var(--ice); }}
[data-testid="stDataFrame"] {{ border:1px solid var(--line); border-radius:12px; overflow:hidden; }}
[data-testid="stMetricValue"] {{ color:var(--ink); }}
[data-testid="stMetricLabel"] {{ color:var(--muted); }}
hr {{ border-color:var(--line); }}
[data-testid="stMarkdownContainer"] p, [data-testid="stMarkdownContainer"] h4,
[data-testid="stWidgetLabel"] p {{ color:var(--ink); }}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
[data-testid="stSidebar"] label, [data-testid="stCaptionContainer"] {{ color:var(--muted); }}
[data-baseweb="select"] > div, [data-baseweb="input"] {{ background:var(--raised) !important; border-color:var(--line) !important; color:var(--ink) !important; }}
[data-baseweb="select"] input {{ color:var(--ink) !important; }}
[data-testid="stPlotlyChart"] {{ background:var(--surface); border:1px solid var(--line); border-radius:14px; padding:8px; }}
footer {{ visibility:hidden; }}
@media(max-width:700px) {{ .hero {{ padding:18px; }} .block-container {{ padding-top:1rem; }} }}
</style>
""", unsafe_allow_html=True)

@st.fragment(run_every=None if interval == "Off" else int(interval.split()[0]))
def dashboard_workspace():
    # ---------------- DATA LOADING & CLEANING ----------------
    @st.cache_data
    def load_data(file_path: str, modified_time: int):
        with open(file_path, "r", newline="", encoding="utf-8-sig") as file:
            rows = list(csv.DictReader(file))
        return rows

    def determine_status(row):
        if pd.isna(row["Temperature_C"]) or pd.isna(row["Vibration_mm_s"]):
            return "INSUFFICIENT DATA"
        warnings = []
        if row["Temperature_C"] > TEMP_LIMIT:
            warnings.append("HIGH TEMPERATURE")
        if row["Vibration_mm_s"] > VIBRATION_LIMIT:
            warnings.append("HIGH VIBRATION")
        return " | ".join(warnings) if warnings else "WITHIN DEMO LIMITS"

    if not CSV_FILE.exists() or CSV_FILE.stat().st_size == 0:
        st.markdown('<div class="hero"><div class="eyebrow">Industrial intelligence platform</div><div class="hero-title">VEYRA SYSTEMS</div><div class="hero-sub">Your monitoring workspace is ready. Generate readings to begin.</div></div>', unsafe_allow_html=True)
        st.warning("No sensor data found. Run `python main.py` first, then refresh this page.")
        st.stop()

    try:
        records = load_data(str(CSV_FILE), CSV_FILE.stat().st_mtime_ns)
        df = pd.DataFrame(records)
    except (OSError, csv.Error, pd.errors.ParserError) as error:
        st.error(f"Could not read sensor history: {error}")
        st.stop()

    if df.empty:
        st.warning("The CSV contains no sensor readings.")
        st.stop()

    # Keep only the canonical schema. Extra/duplicate/blank CSV columns are ignored.
    canonical = ["Timestamp", "Temperature_C", "Vibration_mm_s", "Current_A", "Status"]
    for column in canonical:
        if column not in df.columns:
            df[column] = None
    df = df[canonical].copy()

    numeric_columns = ["Temperature_C", "Vibration_mm_s", "Current_A"]
    for column in numeric_columns:
        df[column] = pd.to_numeric(df[column], errors="coerce")
    df["Timestamp"] = pd.to_datetime(df["Timestamp"], errors="coerce")

    missing_status = df["Status"].isna() | df["Status"].astype(str).str.strip().eq("")
    df.loc[missing_status, "Status"] = df.loc[missing_status].apply(determine_status, axis=1)
    df["Status"] = df["Status"].fillna("INSUFFICIENT DATA").astype(str).str.strip()
    df = df.dropna(subset=numeric_columns, how="all").copy()
    if df.empty:
        st.warning("No valid numeric sensor readings were found.")
        st.stop()

    df["Reading"] = range(1, len(df) + 1)
    df["Alert"] = df["Status"].str.contains("HIGH", case=False, na=False)
    df["Machine State"] = df["Status"].apply(
        lambda s: "ALERT" if "HIGH" in s.upper() else ("CHECK DATA" if "INSUFFICIENT" in s.upper() else "NORMAL")
    )

    filtered = df.copy()
    if time_choice != "All available":
        n = int(time_choice.split()[1])
        filtered = filtered.tail(n)
    if status_choice == "Alerts only":
        filtered = filtered[filtered["Alert"]]
    elif status_choice == "Normal only":
        filtered = filtered[~filtered["Alert"]]

    latest = df.iloc[-1]
    latest_status = str(latest["Status"])
    has_alert = bool(latest["Alert"])
    alert_count = int(df["Alert"].sum())
    normal_count = int((~df["Alert"]).sum())
    latest_temp = latest["Temperature_C"]
    latest_vib = latest["Vibration_mm_s"]
    latest_current = latest["Current_A"]

    def fmt(value, suffix):
        return f"{value:.1f}{suffix}" if pd.notna(value) else "N/A"

    # ---------------- HERO HEADER ----------------
    status_class = "status-warn" if has_alert or latest["Machine State"] == "CHECK DATA" else "status-ok"
    status_label = "ATTENTION REQUIRED" if has_alert else ("CHECK DATA" if latest["Machine State"] == "CHECK DATA" else "SYSTEM NOMINAL")
    st.markdown(f"""
    <div class="hero">
      <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:18px;flex-wrap:wrap;">
        <div>
          <div class="eyebrow">VEYRA SYSTEMS / Telemetry workspace</div>
          <div class="hero-title">VEYRA SYSTEMS <span style="color:var(--ice)">/</span> Command Center</div>
          <div class="hero-sub">Intelligence in every signal. · Simulated machine telemetry and operational alerts.</div>
        </div>
        <div style="display:flex;flex-direction:column;align-items:flex-end;gap:10px;">
          <div class="pill"><span class="dot"></span> SIMULATION WORKSPACE</div>
          <div class="{status_class}">{'⚠' if has_alert else '✓'} {status_label}</div>
        </div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    # Compact overview of the single simulated machine in the CSV.
    if view == "Overview":
        state = str(latest["Machine State"])
        st.markdown(f'<div class="panel"><div class="small-label">Device overview · 01</div><div style="display:flex;justify-content:space-between;align-items:center;gap:12px;margin-top:8px"><strong>Simulated machine</strong><span class="{"status-warn" if state != "NORMAL" else "status-ok"}">{state}</span></div></div>', unsafe_allow_html=True)

    # ---------------- KPI CARDS ----------------
    st.markdown('<div class="section-head"><span class="section-mark"></span> Live snapshot <span style="color:#7189a5;font-size:.78rem;font-weight:500">· latest recorded sample</span></div>', unsafe_allow_html=True)
    k1, k2, k3, k4 = st.columns(4)

    def kpi_card(container, icon, label, value, foot, accent="#67e8f9"):
        container.markdown(f"""
        <div class="kpi">
          <div class="kpi-top"><span>{label}</span><span class="kpi-icon" style="color:{accent}">{icon}</span></div>
          <div class="kpi-value">{value}</div>
          <div class="kpi-foot">{foot}</div>
        </div>""", unsafe_allow_html=True)

    kpi_card(k1, "🌡", "TEMPERATURE", fmt(latest_temp, " °C"), f"Demo threshold · {TEMP_LIMIT} °C", "#fbbf24")
    kpi_card(k2, "〰", "VIBRATION", fmt(latest_vib, " mm/s"), f"Demo threshold · {VIBRATION_LIMIT} mm/s", "#67e8f9")
    kpi_card(k3, "ϟ", "ELECTRICAL CURRENT", fmt(latest_current, " A"), "Latest simulated reading", "#c4b5fd")
    kpi_card(k4, "◈", "ALERT EVENTS", str(alert_count), f"{normal_count} non-alert readings recorded", "#fb7185")

    st.markdown("")

    # ---------------- PLOTLY HELPERS ----------------
    plot_layout = dict(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Segoe UI, Arial, sans-serif", color=ink, size=11),
        margin=dict(l=12, r=12, t=78, b=12),
        xaxis=dict(showgrid=False, zeroline=False, color=muted, linecolor="#25394f"),
        yaxis=dict(showgrid=True, gridcolor="rgba(125,155,190,.13)", zeroline=False, color=muted),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
        hoverlabel=dict(bgcolor="#10243a", bordercolor="#3d718e", font_color="#f2f7ff"),
    )
    def sensor_figure(data, column, title, color, threshold=None, unit=""):
        fig = go.Figure()
        x = data["Timestamp"] if data["Timestamp"].nunique() > 1 else data["Reading"]
        fig.add_trace(go.Scatter(
            x=x, y=data[column], mode="lines+markers", name=title,
            line=dict(color=color, width=3, shape="spline"),
            marker=dict(size=6, color=color, line=dict(width=1, color="#07111f")),
            connectgaps=False,
            hovertemplate=f"<b>{title}</b><br>%{{x}}<br>%{{y:.2f}} {unit}<extra></extra>",
        ))
        if threshold is not None:
            fig.add_hline(y=threshold, line_dash="dash", line_color="#f59e0b", line_width=1.5,
                          annotation_text=f"Demo limit · {threshold}", annotation_position="top left",
                          annotation_font_color="#fbbf24")
        fig.update_layout(**plot_layout, title=dict(text=title, x=.02, y=.98, yanchor="top", font=dict(size=15, color=ink)), height=310)
        fig.update_yaxes(title_text=unit)
        fig.update_xaxes(title_text="Timestamp" if data["Timestamp"].nunique() > 1 else "Reading")
        return fig

    def show_chart(fig, key):
        st.plotly_chart(fig, width="stretch", config={"displaylogo": False, "scrollZoom": True}, key=key)

    # ---------------- OVERVIEW ----------------
    if view == "Overview":
        left, right = st.columns([1.6, 1])
        with left:
            st.markdown('<div class="section-head"><span class="section-mark"></span> Sensor telemetry</div>', unsafe_allow_html=True)
            chart_data = filtered.copy()
            if chart_data.empty:
                st.info("No readings match the selected filters.")
            else:
                selected = ["Temperature_C", "Vibration_mm_s", "Current_A"] if sensor_choice == "All sensors" else [{
                    "Temperature": "Temperature_C", "Vibration": "Vibration_mm_s", "Current": "Current_A"
                }[sensor_choice]]
                if len(selected) == 1:
                    col = selected[0]
                    config = {
                        "Temperature_C": ("Temperature", "#fbbf24", TEMP_LIMIT, "°C"),
                        "Vibration_mm_s": ("Vibration", "#4dd8ef", VIBRATION_LIMIT, "mm/s"),
                        "Current_A": ("Electrical current", "#b8a3ff", None, "A"),
                    }[col]
                    show_chart(sensor_figure(chart_data, col, config[0], config[1], config[2], config[3]), "overview_single")
                else:
                    fig = go.Figure()
                    for col, name, color in [
                        ("Temperature_C", "Temperature (°C)", "#fbbf24"),
                        ("Vibration_mm_s", "Vibration (mm/s)", "#4dd8ef"),
                        ("Current_A", "Current (A)", "#b8a3ff"),
                    ]:
                        fig.add_trace(go.Scatter(x=chart_data["Timestamp"] if chart_data["Timestamp"].nunique() > 1 else chart_data["Reading"],
                            y=chart_data[col], mode="lines+markers", name=name, line=dict(color=color, width=2.5),
                            marker=dict(size=5), connectgaps=False))
                    fig.update_layout(**plot_layout, title=dict(text="Multi-sensor overview", x=.02, y=.98, yanchor="top"), height=330)
                    show_chart(fig, "overview_multi")
                    st.caption("Each sensor retains its native unit. Select one sensor for a focused view with its threshold line.")
        with right:
            st.markdown('<div class="section-head"><span class="section-mark"></span> Machine health</div>', unsafe_allow_html=True)
            gauge_value = 100 if not has_alert else max(15, 100 - 25 * latest_status.upper().count("HIGH"))
            gauge_color = "#34d399" if not has_alert else "#fb7185"
            gauge = go.Figure(go.Indicator(
                mode="gauge+number", value=gauge_value, number={"suffix":"%", "font":{"size":35, "color":ink}},
                title={"text":"DEMO HEALTH INDEX", "font":{"size":12, "color":muted}},
                gauge={"axis":{"range":[0,100], "tickwidth":1, "tickcolor":"#50647d"},
                       "bar":{"color":gauge_color, "thickness":.28}, "bgcolor":raised,
                       "borderwidth":0, "steps":[{"range":[0,40],"color":"#351d2b"},{"range":[40,70],"color":"#392e19"},{"range":[70,100],"color":"#12342f"}],
                       "threshold":{"line":{"color":ink,"width":3},"thickness":.8,"value":gauge_value}}
            ))
            gauge.update_layout(paper_bgcolor="rgba(0,0,0,0)", font_color=ink, height=250, margin=dict(l=20,r=20,t=45,b=8))
            show_chart(gauge, "health_gauge")
            if has_alert:
                st.markdown(f'<div class="status-warn">⚠ {escape(latest_status)}</div>', unsafe_allow_html=True)
            elif latest["Machine State"] == "CHECK DATA":
                st.markdown('<div class="status-warn">Check latest sensor data</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="status-ok">✓ All latest readings within demo limits</div>', unsafe_allow_html=True)
            st.caption("Health index is a simple demonstration indicator, not a validated industrial health score.")

        if show_events:
            st.markdown('<div class="section-head"><span class="section-mark"></span> Recent events</div>', unsafe_allow_html=True)
        recent = df.tail(5).iloc[::-1]
        if recent.empty:
            st.caption("No recent events.")
        for _, row in (recent if show_events else recent.iloc[:0]).iterrows():
            ts = row["Timestamp"].strftime("%Y-%m-%d %H:%M:%S") if pd.notna(row["Timestamp"]) else f"Reading #{row['Reading']}"
            is_alert = bool(row["Alert"])
            row_class = "alert-critical" if is_alert else "alert-ok"
            symbol = "⚠" if is_alert else "✓"
            st.markdown(f'<div class="alert-row {row_class}"><div style="display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;"><strong>{symbol} {escape(str(row["Status"]))}</strong><span style="color:var(--muted);font-size:.8rem">{ts}</span></div><div style="color:var(--muted);font-size:.82rem;margin-top:6px">Temp: {fmt(row["Temperature_C"], " °C")} &nbsp;·&nbsp; Vibration: {fmt(row["Vibration_mm_s"], " mm/s")} &nbsp;·&nbsp; Current: {fmt(row["Current_A"], " A")}</div></div>', unsafe_allow_html=True)

    # ---------------- SENSOR ANALYTICS ----------------
    elif view == "Sensor analytics":
        st.markdown('<div class="section-head"><span class="section-mark"></span> Deep-dive analytics</div>', unsafe_allow_html=True)
        if filtered.empty:
            st.info("No readings match the selected filters.")
        else:
            a, b = st.columns(2)
            with a:
                show_chart(sensor_figure(filtered, "Temperature_C", "Temperature over time", "#fbbf24", TEMP_LIMIT, "°C"), "analytics_temp")
                show_chart(sensor_figure(filtered, "Current_A", "Electrical current over time", "#b8a3ff", None, "A"), "analytics_current")
            with b:
                show_chart(sensor_figure(filtered, "Vibration_mm_s", "Vibration over time", "#4dd8ef", VIBRATION_LIMIT, "mm/s"), "analytics_vibration")
                counts = filtered["Machine State"].value_counts().rename_axis("State").reset_index(name="Count")
                pie = px.pie(counts, names="State", values="Count", hole=.68, title="Reading status distribution",
                             color="State", color_discrete_map={"NORMAL":"#34d399","ALERT":"#fb7185","CHECK DATA":"#fbbf24"})
                pie.update_layout(**{**plot_layout, "height": 310, "legend": dict(orientation="h", y=-.1)})
                pie.update_traces(textposition="inside", textinfo="percent", marker=dict(line=dict(color="#0b1726",width=3)))
                show_chart(pie, "status_distribution")
            st.markdown('<div class="section-head"><span class="section-mark"></span> Summary statistics</div>', unsafe_allow_html=True)
            stats = filtered[numeric_columns].agg(["mean", "min", "max"]).T.reset_index().rename(columns={"index":"Sensor", "mean":"Average", "min":"Minimum", "max":"Maximum"})
            stats["Sensor"] = stats["Sensor"].map({"Temperature_C":"Temperature (°C)","Vibration_mm_s":"Vibration (mm/s)","Current_A":"Current (A)"})
            st.dataframe(stats.round(2), width="stretch", hide_index=True)

    # ---------------- ALERT CENTER ----------------
    elif view == "Alert center":
        st.markdown('<div class="section-head"><span class="section-mark"></span> Alert center</div>', unsafe_allow_html=True)
        alerts = filtered[filtered["Alert"]].copy().iloc[::-1]
        m1, m2, m3 = st.columns(3)
        m1.metric("Total alerts in history", alert_count)
        m2.metric("Alerts in current filter", len(alerts))
        m3.metric("Latest machine state", "ALERT" if has_alert else "NORMAL")
        if alerts.empty:
            st.markdown('<div class="status-ok">✓ No alerts in the selected readings.</div>', unsafe_allow_html=True)
        else:
            for _, row in alerts.iterrows():
                ts = row["Timestamp"].strftime("%Y-%m-%d %H:%M:%S") if pd.notna(row["Timestamp"]) else f"Reading #{row['Reading']}"
                severity = "CRITICAL" if row["Status"].count("HIGH") > 1 else "WARNING"
                st.markdown(f'<div class="alert-row alert-critical"><div style="display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;"><strong>🔴 {severity} · {escape(str(row["Status"]))}</strong><span style="color:var(--muted);font-size:.8rem">{ts}</span></div><div style="color:var(--muted);font-size:.86rem;margin-top:7px">Temperature: {fmt(row["Temperature_C"], " °C")} &nbsp;·&nbsp; Vibration: {fmt(row["Vibration_mm_s"], " mm/s")} &nbsp;·&nbsp; Current: {fmt(row["Current_A"], " A")}</div></div>', unsafe_allow_html=True)

    # ---------------- DATA EXPLORER ----------------
    elif view == "Data explorer":
        st.markdown('<div class="section-head"><span class="section-mark"></span> Sensor data explorer</div>', unsafe_allow_html=True)
        search = st.text_input("⌕ Search status or timestamp", placeholder="Try: HIGH VIBRATION, NORMAL, or a date…")
        table_df = filtered.copy()
        if search.strip():
            mask = table_df["Status"].str.contains(search.strip(), case=False, na=False)
            if table_df["Timestamp"].notna().any():
                mask = mask | table_df["Timestamp"].astype(str).str.contains(search.strip(), case=False, na=False, regex=False)
            table_df = table_df[mask]
        table_df = table_df.iloc[::-1].copy()
        table_df["Timestamp"] = table_df["Timestamp"].dt.strftime("%Y-%m-%d %H:%M:%S").fillna("Unavailable")
        table_df = table_df.rename(columns={
            "Temperature_C":"Temperature (°C)", "Vibration_mm_s":"Vibration (mm/s)",
            "Current_A":"Current (A)", "Machine State":"Machine state"
        })
        visible_cols = ["Reading", "Timestamp", "Temperature (°C)", "Vibration (mm/s)", "Current (A)", "Status", "Machine state"]
        table_df = table_df[visible_cols]
        st.caption(f"{len(table_df)} readings shown · sorted newest first")
        st.dataframe(
            table_df, width="stretch", hide_index=True, height=420,
            column_config={
                "Reading": st.column_config.NumberColumn("Reading #", format="%d"),
                "Temperature (°C)": st.column_config.NumberColumn(format="%.2f"),
                "Vibration (mm/s)": st.column_config.NumberColumn(format="%.2f"),
                "Current (A)": st.column_config.NumberColumn(format="%.2f"),
                "Status": st.column_config.TextColumn("Status"),
            },
        )
        csv_data = table_df.to_csv(index=False).encode("utf-8")
        st.download_button("⬇ Download filtered data (CSV)", data=csv_data, file_name="veyra_filtered_readings.csv", mime="text/csv")
        st.caption("Legacy rows are normalized for display. The original CSV is not rewritten.")

    # ---------------- FOOTER ----------------
    st.divider()
    foot1, foot2 = st.columns([2, 1])
    with foot1:
        st.caption("VEYRA SYSTEMS · Industrial IoT Monitoring Simulator · Built with Python, Streamlit, Pandas & Plotly")
    with foot2:
        st.caption(f"{len(df)} readings loaded · {datetime.now().strftime('%d %b %Y, %H:%M')} local app time")
    st.caption("Simulation only. Thresholds are illustrative, not certified industrial safety limits. The health index is a demo visualization, not a validated safety assessment.")


dashboard_workspace()
