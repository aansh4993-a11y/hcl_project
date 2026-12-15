from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

# ---------------------------------------------------------------- config ----
st.set_page_config(
    page_title="PeoplePulse | Attrition Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "processed" / "employees_clean.csv"
REQUIRED = {"Attrition", "Department", "Gender", "YearsAtCompany", "MonthlyIncome"}
TENURE_ORDER = ["0-1 years", "2-5 years", "6-10 years", "11+ years", "Unknown"]

# PeoplePulse HR design tokens
NAVY = "#00355F"      # primary: normal bars, headings
CRIMSON = "#BA1A1A"   # error: reserved for the highest-attrition bar only
OUTLINE = "#C2C7D1"
TEXT = "#191C1F"
MUTED = "#42474F"

# ------------------------------------------------------------------ style ----
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Alata&family=Instrument+Sans:wght@400;500;600;700&family=Spline+Sans+Mono:wght@400;500&display=swap');

html, body, .stApp, [class*="css"] {font-family:'Instrument Sans', sans-serif;}
[data-testid="stAppViewContainer"] {background:#F9F9FE;}
[data-testid="stHeader"] {background:transparent;}
.block-container {padding-top:1.5rem; padding-bottom:2rem; max-width:1440px;}

h1, h2, h3 {font-family:'Alata', sans-serif !important; font-weight:400 !important; color:#00355F;}
h1 {letter-spacing:-0.5px;}
.eyebrow {font-family:'Spline Sans Mono', monospace; font-size:12px; letter-spacing:.6px;
          color:#42474F; text-transform:uppercase; margin-top:-0.6rem;}

[data-testid="stMetric"] {background:#FFFFFF; border:1px solid #C2C7D1; border-radius:8px; padding:16px;}
[data-testid="stMetricLabel"] p {font-size:12px; font-weight:600; color:#42474F;
                                 text-transform:uppercase; letter-spacing:.2px;}
[data-testid="stMetricValue"] {font-family:'Alata', sans-serif; color:#191C1F;
                               font-variant-numeric:tabular-nums;}

section[data-testid="stSidebar"] {background:#F3F3F8; border-right:1px solid #C2C7D1;}
span[data-baseweb="tag"] {background:#0F4C81 !important; border-radius:9999px !important;}
span[data-baseweb="tag"] * {color:#FFFFFF !important;}

div[data-testid="stPlotlyChart"] {background:#FFFFFF; border:1px solid #C2C7D1;
                                  border-radius:8px; padding:8px;}
</style>
""",
    unsafe_allow_html=True,
)


# --------------------------------------------------------------- helpers ----
@st.cache_data
def load_data(path: Path) -> pd.DataFrame:
    return pd.read_csv(path)


def rate_table(frame: pd.DataFrame, col: str, order=None) -> pd.DataFrame:
    """Employees, leavers and attrition rate (%) for each value of `col`."""
    labels = frame[col].astype(object).fillna("Unknown").astype(str)
    g = (
        frame.assign(**{col: labels})
        .groupby(col)
        .agg(Employees=("Attrition", "size"),
             Leavers=("Attrition", lambda s: (s == "Yes").sum()))
        .reset_index()
    )
    g["Attrition rate"] = g["Leavers"] / g["Employees"] * 100
    if order:
        rank = {name: i for i, name in enumerate(order)}
        g = g.sort_values(col, key=lambda s: s.map(rank).fillna(len(rank)))
    return g


def bar_chart(g: pd.DataFrame, col: str):
    """Navy bars; only the highest-attrition bar is crimson."""
    top = g["Attrition rate"].idxmax()
    colors = [CRIMSON if i == top else NAVY for i in g.index]
    peak = g["Attrition rate"].max()

    fig = px.bar(g, x=col, y="Attrition rate", text="Attrition rate")
    fig.update_traces(
        marker_color=colors,
        texttemplate="%{text:.1f}%",
        textposition="outside",
        cliponaxis=False,
        customdata=g[["Employees", "Leavers"]],
        hovertemplate=("<b>%{x}</b><br>Attrition rate: %{y:.1f}%<br>"
                       "%{customdata[1]:,} of %{customdata[0]:,} left<extra></extra>"),
    )
    fig.update_layout(
        height=340,
        margin=dict(l=8, r=8, t=24, b=8),
        showlegend=False,
        bargap=0.35,
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        font=dict(family="Instrument Sans, sans-serif", color=MUTED, size=12),
        xaxis=dict(title="", showgrid=False, linecolor=OUTLINE),
        yaxis=dict(title="Attrition rate (%)", gridcolor="#EDEDF3", zeroline=False,
                   range=[0, peak * 1.25 if peak > 0 else 1]),
    )
    return fig


# ----------------------------------------------------------------- header ----
st.title("PeoplePulse")
st.markdown('<p class="eyebrow">Employee attrition intelligence / HR analytics</p>',
            unsafe_allow_html=True)

if not DATA.exists():
    st.warning("Your cleaned dataset is not here yet. Follow SETUP.md: add the CSV to "
               "data/raw, then run python python/clean_data.py.")
    st.stop()

df = load_data(DATA)
if not REQUIRED.issubset(df.columns):
    st.error("The cleaned CSV is missing required columns. Run the cleaning script again.")
    st.stop()

# ---------------------------------------------------------------- filters ----
st.sidebar.header("Filters")
departments = sorted(df["Department"].dropna().astype(str).unique())
genders = sorted(df["Gender"].dropna().astype(str).unique())
sel_dept = st.sidebar.multiselect("Department", departments, default=departments)
sel_gender = st.sidebar.multiselect("Gender", genders, default=genders)

has_tenure = "TenureBand" in df
tenure_options = sorted(df["TenureBand"].dropna().astype(str).unique()) if has_tenure else []
sel_tenure = st.sidebar.multiselect("Tenure band", tenure_options, default=tenure_options)

mask = df["Department"].astype(str).isin(sel_dept) & df["Gender"].astype(str).isin(sel_gender)
if has_tenure and sel_tenure:
    mask &= df["TenureBand"].astype(str).isin(sel_tenure)
f = df[mask].copy()

if f.empty:
    st.info("No employees match the selected filters. Widen the filters in the sidebar.")
    st.stop()

# -------------------------------------------------------------------- KPIs ----
total = len(f)
leavers = int((f["Attrition"] == "Yes").sum())
rate = leavers / total * 100
avg_tenure = f["YearsAtCompany"].mean()
avg_income = f["MonthlyIncome"].mean()

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Employees", f"{total:,}")
k2.metric("Attrition rate", f"{rate:.1f}%")
k3.metric("Employees left", f"{leavers:,}")
k4.metric("Average tenure", f"{avg_tenure:.1f} yrs" if pd.notna(avg_tenure) else "n/a")
k5.metric("Avg monthly income", f"${avg_income:,.0f}" if pd.notna(avg_income) else "n/a")

st.divider()

# ----------------------------------------------------------------- charts ----
dep = rate_table(f, "Department")
top_dep = dep.loc[dep["Attrition rate"].idxmax()]

left, right = st.columns([1.15, 1])
with left:
    st.subheader(f"{top_dep['Department']} has the highest attrition ({top_dep['Attrition rate']:.1f}%)")
    st.plotly_chart(bar_chart(dep, "Department"), use_container_width=True)
with right:
    st.subheader("Attrition by tenure")
    if has_tenure:
        st.plotly_chart(bar_chart(rate_table(f, "TenureBand", TENURE_ORDER), "TenureBand"),
                        use_container_width=True)
    else:
        st.caption("TenureBand column not found in the cleaned data.")

st.divider()

left, right = st.columns(2)
with left:
    st.subheader("Attrition by salary band")
    if "SalaryBand" in f:
        # order bands from lowest to highest pay using the average income in each band
        sal_order = (f.groupby("SalaryBand")["MonthlyIncome"].mean()
                     .sort_values().index.astype(str).tolist())
        st.plotly_chart(bar_chart(rate_table(f, "SalaryBand", sal_order), "SalaryBand"),
                        use_container_width=True)
    else:
        st.caption("SalaryBand column not found in the cleaned data.")
with right:
    st.subheader("Attrition by gender")
    st.plotly_chart(bar_chart(rate_table(f, "Gender"), "Gender"), use_container_width=True)

# ------------------------------------------------------------------ detail ----
st.subheader("Department detail")
st.dataframe(
    dep,
    use_container_width=True,
    hide_index=True,
    column_config={
        "Employees": st.column_config.NumberColumn(format="%d"),
        "Leavers": st.column_config.NumberColumn(format="%d"),
        "Attrition rate": st.column_config.NumberColumn(format="%.1f%%"),
    },
)

with st.expander("Methodology & interpretation"):
    st.write("Attrition rate = employees with Attrition = Yes ÷ employees in the selected group × 100.")
    st.write("This dataset is a fictional, static practice dataset. It has no hire or exit dates, "
             "so this is not a monthly trend or an annualised rate.")
    st.write("These are associations, not proof that salary, gender, department or tenure "
             "causes employees to leave.")
