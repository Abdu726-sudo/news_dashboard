"""
app.py — Online News Popularity Dashboard
Exploratory Data Analysis Project
"""

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from filters import load_data, apply_filters, CHANNEL_COLS, WEEKDAY_COLS
import charts

# ── Page Config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Online News Popularity Dashboard",
    page_icon="📰",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS (dark, professional) ──────────────────────────────────────────
st.markdown("""
<style>
  .stApp { background-color: #0f1117; color: #fafafa; }
  section[data-testid="stSidebar"] { background-color: #1a1d2e; }
  section[data-testid="stSidebar"] * { color: #fafafa !important; }

  .kpi-card {
      background: linear-gradient(135deg, #1e2235, #252840);
      border-left: 4px solid #4C72B0;
      border-radius: 8px;
      padding: 16px 20px;
      margin: 4px 0;
  }
  .kpi-card.accent { border-left-color: #DD8452; }
  .kpi-card.green  { border-left-color: #55A868; }
  .kpi-card.red    { border-left-color: #C44E52; }
  .kpi-label { font-size: 0.78rem; color: #aab2c8; text-transform: uppercase; letter-spacing: 0.05em; }
  .kpi-value { font-size: 1.7rem; font-weight: 700; color: #fafafa; }
  .kpi-sub   { font-size: 0.72rem; color: #7a8299; }

  h2, h3 { color: #c9d1f0 !important; }
  .section-divider { border-top: 1px solid #2a2d3e; margin: 18px 0; }

  .chart-box {
      background: #1a1d2e;
      border-radius: 10px;
      padding: 12px;
      margin-bottom: 10px;
  }
</style>
""", unsafe_allow_html=True)


# ── Load Data ─────────────────────────────────────────────────────────────────
@st.cache_data
def get_data():
    return load_data()

df_raw = get_data()


# ── Sidebar Filters ───────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🔧 Dashboard Filters")
    st.markdown("---")

    all_channels = sorted(df_raw["channel"].unique().tolist())
    selected_channels = st.multiselect(
        "📡 Channel(s)",
        options=all_channels,
        default=[],
        placeholder="All channels",
    )

    all_weekdays = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    selected_weekdays = st.multiselect(
        "📅 Day(s) of Week",
        options=all_weekdays,
        default=[],
        placeholder="All days",
    )

    shares_min = int(df_raw["shares"].min())
    shares_max = int(df_raw["shares"].quantile(0.99))
    shares_range = st.slider(
        "📊 Shares Range",
        min_value=shares_min,
        max_value=shares_max,
        value=(shares_min, shares_max),
        step=100,
    )

    kw_min = int(df_raw["num_keywords"].min())
    kw_max = int(df_raw["num_keywords"].max())
    keywords_range = st.slider(
        "🔑 Number of Keywords",
        min_value=kw_min,
        max_value=kw_max,
        value=(kw_min, kw_max),
        step=1,
    )

    search_text = st.text_input("🔍 Search (channel / weekday / bucket)", value="")

    st.markdown("---")
    if st.button("🔄 Reset All Filters", use_container_width=True):
        st.rerun()

    st.markdown("---")
    st.caption("📰 Online News Popularity\nEDA Project — Streamlit Dashboard")


# ── Apply Filters ─────────────────────────────────────────────────────────────
df = apply_filters(
    df_raw,
    channels=selected_channels if selected_channels else None,
    weekdays=selected_weekdays if selected_weekdays else None,
    shares_range=shares_range,
    keywords_range=keywords_range,
    search_text=search_text,
)


# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("# 📰 Online News Popularity Dashboard")
st.markdown(
    "Analyzing **Mashable articles** across channels, days, and content features "
    "to uncover what drives virality and social sharing."
)
st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)


# ── KPI Summary Cards ─────────────────────────────────────────────────────────
c1, c2, c3, c4, c5 = st.columns(5)

total   = len(df)
avg_sh  = df["shares"].mean() if total > 0 else 0
max_sh  = df["shares"].max() if total > 0 else 0
min_sh  = df["shares"].min() if total > 0 else 0
pop_pct = (df["is_popular"].mean() * 100) if total > 0 else 0

with c1:
    st.markdown(f"""
    <div class="kpi-card">
      <div class="kpi-label">Total Records</div>
      <div class="kpi-value">{total:,}</div>
      <div class="kpi-sub">articles after filters</div>
    </div>""", unsafe_allow_html=True)

with c2:
    st.markdown(f"""
    <div class="kpi-card accent">
      <div class="kpi-label">Avg Shares</div>
      <div class="kpi-value">{avg_sh:,.0f}</div>
      <div class="kpi-sub">per article</div>
    </div>""", unsafe_allow_html=True)

with c3:
    st.markdown(f"""
    <div class="kpi-card green">
      <div class="kpi-label">Max Shares</div>
      <div class="kpi-value">{max_sh:,}</div>
      <div class="kpi-sub">highest viral article</div>
    </div>""", unsafe_allow_html=True)

with c4:
    st.markdown(f"""
    <div class="kpi-card red">
      <div class="kpi-label">Min Shares</div>
      <div class="kpi-value">{min_sh:,}</div>
      <div class="kpi-sub">least shared article</div>
    </div>""", unsafe_allow_html=True)

with c5:
    st.markdown(f"""
    <div class="kpi-card">
      <div class="kpi-label">Popularity Rate</div>
      <div class="kpi-value">{pop_pct:.1f}%</div>
      <div class="kpi-sub">≥ 1,400 shares</div>
    </div>""", unsafe_allow_html=True)

st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

if total == 0:
    st.warning("⚠️ No data matches the current filters. Please adjust the filters in the sidebar.")
    st.stop()


# ── Section 1: Distribution Overview ─────────────────────────────────────────
st.markdown("## 📊 Distribution Overview")
col1, col2 = st.columns(2)

with col1:
    st.markdown("### Channel Split (Pie Chart)")
    fig = charts.pie_chart(df)
    st.pyplot(fig)
    plt.close(fig)

with col2:
    st.markdown("### Shares Distribution (Histogram)")
    fig = charts.histogram(df, column="shares")
    st.pyplot(fig)
    plt.close(fig)

st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)


# ── Section 2: Trends ─────────────────────────────────────────────────────────
st.markdown("## 📈 Trend Analysis")
col1, col2 = st.columns(2)

with col1:
    st.markdown("### Shares Over Article Age (Line Chart)")
    fig = charts.line_chart(df)
    if fig:
        st.pyplot(fig)
        plt.close(fig)
    else:
        st.info("timedelta column not available.")

with col2:
    st.markdown("### Cumulative Articles Over Time (Area Chart)")
    fig = charts.area_chart(df)
    if fig:
        st.pyplot(fig)
        plt.close(fig)
    else:
        st.info("timedelta column not available.")

st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)


# ── Section 3: Categorical Comparisons ───────────────────────────────────────
st.markdown("## 📊 Categorical Comparisons")
col1, col2 = st.columns(2)

with col1:
    st.markdown("### Avg Shares by Weekday (Bar Chart)")
    fig = charts.bar_chart(df)
    st.pyplot(fig)
    plt.close(fig)

with col2:
    st.markdown("### Article Count by Channel (Count Plot)")
    fig = charts.count_plot(df)
    st.pyplot(fig)
    plt.close(fig)

st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)


# ── Section 4: Relationships & Spread ────────────────────────────────────────
st.markdown("## 🔬 Relationships & Spread")
col1, col2 = st.columns(2)

with col1:
    st.markdown("### Content Length vs Shares (Scatter Plot)")
    fig = charts.scatter_plot(df)
    st.pyplot(fig)
    plt.close(fig)

with col2:
    st.markdown("### Shares per Channel (Box Plot)")
    fig = charts.box_plot(df)
    st.pyplot(fig)
    plt.close(fig)

st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)


# ── Section 5: Statistical Deep Dive ─────────────────────────────────────────
st.markdown("## 🧮 Statistical Deep Dive")
col1, col2 = st.columns(2)

with col1:
    st.markdown("### Feature Correlation (Heatmap)")
    fig = charts.heatmap(df)
    st.pyplot(fig)
    plt.close(fig)

with col2:
    st.markdown("### Shares Distribution Density (Violin Plot)")
    fig = charts.violin_plot(df)
    st.pyplot(fig)
    plt.close(fig)

st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)


# ── Section 6: Raw Data Preview ───────────────────────────────────────────────
st.markdown("## 🗂️ Filtered Data Preview")
preview_cols = [
    "channel", "weekday", "shares", "shares_bucket",
    "n_tokens_title", "n_tokens_content", "num_keywords",
    "global_subjectivity", "global_sentiment_polarity",
]
preview_cols = [c for c in preview_cols if c in df.columns]
st.dataframe(
    df[preview_cols].head(200).reset_index(drop=True),
    use_container_width=True,
    height=280,
)
st.caption(f"Showing first 200 of {total:,} filtered rows.")

st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
st.markdown(
    "<div style='text-align:center;color:#555;font-size:0.8rem;'>"
    "Online News Popularity Dashboard · EDA Course · Streamlit</div>",
    unsafe_allow_html=True,
)
