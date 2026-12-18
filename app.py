"""
app.py
------
Interactive Streamlit HR Analytics Dashboard for HR Leaders & Non-Technical Stakeholders.
Run locally with:
    streamlit run app.py
"""

from __future__ import annotations

import json
from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"

st.set_page_config(
    page_title="HR Analytics & Attrition Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Subtle clean CSS
st.markdown(
    """
    <style>
    .block-container { padding-top: 1.4rem; padding-bottom: 2rem; }
    div[data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-top: 4px solid #1B365D;
        padding: 14px 16px;
        border-radius: 8px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data
def load_assets():
    df = pd.read_csv(DATA_DIR / "hr_analytics_dataset.csv")
    trends = pd.read_csv(DATA_DIR / "quarterly_hr_trends.csv")
    with open(DATA_DIR / "statistical_summary.json", "r", encoding="utf-8") as f:
        summary = json.load(f)
    return df, trends, summary


df, trends, summary = load_assets()

# Sidebar Filters
st.sidebar.header("Workforce Filters")
selected_depts = st.sidebar.multiselect(
    "Department",
    options=sorted(df["Department"].unique()),
    default=sorted(df["Department"].unique()),
)
selected_modes = st.sidebar.multiselect(
    "Work Mode",
    options=sorted(df["WorkMode"].unique()),
    default=sorted(df["WorkMode"].unique()),
)
selected_ot = st.sidebar.radio(
    "Overtime Status",
    options=["All", "Yes", "No"],
    index=0,
)
selected_levels = st.sidebar.multiselect(
    "Job Level",
    options=sorted(df["JobLevel"].unique()),
    default=sorted(df["JobLevel"].unique()),
)

filtered = df[
    df["Department"].isin(selected_depts)
    & df["WorkMode"].isin(selected_modes)
    & df["JobLevel"].isin(selected_levels)
].copy()
if selected_ot != "All":
    filtered = filtered[filtered["OverTime"] == selected_ot]

filtered["AttritionBin"] = (filtered["Attrition"] == "Yes").astype(int)

# Header
st.title("Executive HR Analytics Dashboard — Retention & Workforce Storytelling")
st.caption(
    "Designed for HR Professionals & Business Leaders | N = 1,470 Employees | "
    "8-Quarter Trend (2025 Q1 – 2026 Q4) | Statistical Significance Validated (α = 0.05)"
)

if filtered.empty:
    st.warning("No employee records match the selected filters. Adjust the sidebar filters.")
    st.stop()

# KPI Row
n_total = len(filtered)
n_exits = int(filtered["AttritionBin"].sum())
attr_rate = (n_exits / n_total) * 100
repl_cost = filtered.loc[filtered["Attrition"] == "Yes", "EstimatedReplacementCostUSD"].sum()
avg_inc = filtered["MonthlyIncome"].mean()
avg_sat = filtered["JobSatisfaction"].mean()
ot_share = (filtered["OverTime"] == "Yes").mean() * 100

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Filtered Workforce", f"{n_total:,}", f"{n_total - n_exits:,} Active | {n_exits} Exits")
c2.metric("Attrition Rate", f"{attr_rate:.1f}%", f"{attr_rate - 20.07:+.1f}% vs Co. Avg", delta_color="inverse")
c3.metric("Est. Replacement Cost", f"${repl_cost / 1e6:.2f}M", "Role-weighted cost")
c4.metric("Overtime Prevalence", f"{ot_share:.1f}%", "Key burnout driver")
c5.metric("Avg Monthly Pay", f"${avg_inc:,.0f}", f"Avg Satisfaction: {avg_sat:.2f}/4")

st.info(
    f"**Key Insight:** In the selected cohort (**{n_total:,}** employees), attrition stands at **{attr_rate:.1f}%** "
    f"representing **${repl_cost:,.0f}** in estimated replacement costs. Across the full organization, overtime "
    f"multiplies exit risk by **3.48x** (39.6% vs 11.4%, p < 0.001), peaking at **65.7%** among early-tenure (<2 yrs) overtime staff."
)

tab1, tab2, tab3, tab4 = st.tabs([
    "1. Overview & Quarterly Trends",
    "2. Burnout & Retention Drivers",
    "3. Compensation & Pay Equity",
    "4. High-Risk Cohort Explorer",
])

with tab1:
    col_a, col_b = st.columns(2)
    with col_a:
        dept_grp = (
            filtered.groupby("Department")
            .agg(Headcount=("EmployeeID", "count"), Exits=("AttritionBin", "sum"), Rate=("AttritionBin", lambda s: s.mean() * 100))
            .reset_index()
            .sort_values("Rate", ascending=True)
        )
        fig_dept = px.bar(
            dept_grp,
            x="Rate",
            y="Department",
            orientation="h",
            text=dept_grp.apply(lambda r: f"{r['Rate']:.1f}% ({int(r['Exits'])}/{int(r['Headcount'])})", axis=1),
            color="Rate",
            color_continuous_scale=["#008080", "#E69F00", "#D9534F"],
            title="Attrition Rate by Department",
        )
        fig_dept.add_vline(x=20.07, line_dash="dash", line_color="#1B365D", annotation_text="Company Avg (20.1%)")
        fig_dept.update_layout(coloraxis_showscale=False, xaxis_range=[0, 40], xaxis_title="Attrition Rate (%)")
        st.plotly_chart(fig_dept, use_container_width=True)

    with col_b:
        fig_trend = go.Figure()
        fig_trend.add_trace(go.Bar(x=trends["Quarter"], y=trends["NewHires"], name="New Hires", marker_color="#4DB6AC"))
        fig_trend.add_trace(go.Bar(x=trends["Quarter"], y=trends["TotalExits"], name="Total Exits", marker_color="#D9534F"))
        fig_trend.add_trace(
            go.Scatter(
                x=trends["Quarter"],
                y=trends["AnnualizedAttritionPct"],
                name="Annualized Attrition %",
                yaxis="y2",
                mode="lines+markers",
                line=dict(color="#1B365D", width=3),
            )
        )
        fig_trend.update_layout(
            title="8-Quarter Hiring vs. Exit Flow (2025 Q1 – 2026 Q4)",
            barmode="group",
            yaxis=dict(title="Employees"),
            yaxis2=dict(title="Annualized Attrition (%)", overlaying="y", side="right", range=[8, 20]),
            legend=dict(orientation="h", y=1.12),
        )
        st.plotly_chart(fig_trend, use_container_width=True)

with tab2:
    col_c, col_d = st.columns(2)
    with col_c:
        hm_df = (
            filtered.groupby(["OverTime", "WorkLifeBalance"])["AttritionBin"]
            .mean()
            .mul(100)
            .round(1)
            .unstack(fill_value=0)
        )
        wlb_names = {1: "1: Poor", 2: "2: Fair", 3: "3: Good", 4: "4: Excellent"}
        hm_df.columns = [wlb_names.get(c, str(c)) for c in hm_df.columns]
        fig_hm = px.imshow(
            hm_df,
            text_auto=".1f",
            color_continuous_scale="YlOrRd",
            title="Attrition (%) Heatmap: Overtime × Work-Life Balance",
            labels=dict(x="Work-Life Balance", y="Works Overtime", color="Attrition %"),
        )
        st.plotly_chart(fig_hm, use_container_width=True)

    with col_d:
        ten_order = ["<1 Year", "1–2 Years", "2–5 Years", "5–10 Years", "10+ Years"]
        ten_df = (
            filtered.groupby("TenureBand")
            .agg(Headcount=("EmployeeID", "count"), Rate=("AttritionBin", lambda s: s.mean() * 100))
            .reindex([t for t in ten_order if t in filtered["TenureBand"].unique()])
            .reset_index()
        )
        fig_ten = px.bar(
            ten_df,
            x="TenureBand",
            y="Rate",
            text=ten_df["Rate"].map(lambda v: f"{v:.1f}%"),
            color="Rate",
            color_continuous_scale=["#008080", "#E69F00", "#D9534F"],
            title="Tenure Attrition Curve (The Onboarding Cliff)",
        )
        fig_ten.update_layout(coloraxis_showscale=False, yaxis_title="Attrition Rate (%)", yaxis_range=[0, 55])
        st.plotly_chart(fig_ten, use_container_width=True)

with tab3:
    col_e, col_f = st.columns(2)
    with col_e:
        fig_box = px.box(
            filtered,
            x="Attrition",
            y="MonthlyIncome",
            color="Attrition",
            color_discrete_map={"No": "#008080", "Yes": "#D9534F"},
            title="Monthly Income Distribution: Retained vs. Exited",
        )
        fig_box.update_layout(yaxis_title="Monthly Base Income ($)", showlegend=False)
        st.plotly_chart(fig_box, use_container_width=True)

    with col_f:
        pp_df = (
            filtered.groupby(["JobLevel", "Gender"])["MonthlyIncome"]
            .mean()
            .round(0)
            .reset_index()
        )
        fig_pp = px.bar(
            pp_df,
            x="JobLevel",
            y="MonthlyIncome",
            color="Gender",
            barmode="group",
            color_discrete_map={"Female": "#008080", "Male": "#1B365D"},
            title="Pay Equity Audit: Avg Monthly Income by Job Level & Gender",
        )
        fig_pp.update_layout(xaxis_title="Job Level (1 = Entry, 5 = Leadership)", yaxis_title="Avg Monthly Income ($)")
        st.plotly_chart(fig_pp, use_container_width=True)

with tab4:
    st.subheader("Active High-Risk Retention Watchlist")
    st.caption("Active employees currently working Overtime with <2 years tenure OR Low Job Satisfaction (≤ 2) & Low CompaRatio (< 0.92)")
    active_risk = filtered[
        (filtered["Attrition"] == "No")
        & (
            ((filtered["OverTime"] == "Yes") & (filtered["YearsAtCompany"] < 2.0))
            | ((filtered["JobSatisfaction"] <= 2) & (filtered["CompaRatio"] < 0.92))
        )
    ][
        [
            "EmployeeID", "Department", "JobRole", "JobLevel", "WorkMode",
            "YearsAtCompany", "OverTime", "WorkLifeBalance", "JobSatisfaction",
            "MonthlyIncome", "CompaRatio", "ManagerSupportScore",
        ]
    ].sort_values(["OverTime", "YearsAtCompany"], ascending=[False, True])

    st.write(f"Flagged **{len(active_risk)}** active employees for proactive HR & manager check-ins.")
    st.dataframe(active_risk, use_container_width=True, height=340)
    st.download_button(
        "Download Watchlist CSV",
        data=active_risk.to_csv(index=False).encode("utf-8"),
        file_name="hr_retention_watchlist.csv",
        mime="text/csv",
    )
