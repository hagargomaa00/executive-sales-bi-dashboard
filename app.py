from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Executive Sales BI Dashboard",
    page_icon="📊",
    layout="wide",
)

DATA_PATH = Path("data/sales_data.csv")


@st.cache_data
def load_data(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    df["Order Date"] = pd.to_datetime(df["Order Date"], errors="coerce")
    df["Sales"] = pd.to_numeric(df["Sales"], errors="coerce")
    df = df.dropna(subset=["Order Date", "Sales"]).drop_duplicates()
    return df


try:
    df = load_data(DATA_PATH)
except Exception as exc:
    st.error(f"تعذر تحميل ملف البيانات من المسار النسبي `data/sales_data.csv`: {exc}")
    st.stop()

st.title("📊 Executive Sales BI Dashboard")
st.caption("Interactive business intelligence view built with Streamlit and Plotly")

# --- Sidebar Filters (3 filters) ---
st.sidebar.header("🔎 Filters")

min_date = df["Order Date"].min().date()
max_date = df["Order Date"].max().date()

date_range = st.sidebar.date_input(
    "Order Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)

if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date = end_date = date_range[0] if isinstance(date_range, (list, tuple)) else date_range

regions = sorted(df["Region"].dropna().unique().tolist())
selected_regions = st.sidebar.multiselect(
    "Region",
    options=regions,
    default=regions,
)

categories = sorted(df["Category"].dropna().unique().tolist())
selected_categories = st.sidebar.multiselect(
    "Category",
    options=categories,
    default=categories,
)

filtered_df = df[
    (df["Order Date"].dt.date >= start_date)
    & (df["Order Date"].dt.date <= end_date)
    & (df["Region"].isin(selected_regions))
    & (df["Category"].isin(selected_categories))
].copy()

# --- Empty-state handling ---
if filtered_df.empty:
    st.warning("⚠️ لا توجد بيانات مطابقة للفلاتر المختارة. جرّبي توسيع نطاق التاريخ أو اختيار مناطق/فئات إضافية.")
    st.stop()

# --- KPI Metric Cards (4 KPIs with deltas/targets) ---
total_sales = filtered_df["Sales"].sum()
orders_count = (
    filtered_df["Order ID"].nunique()
    if "Order ID" in filtered_df.columns
    else len(filtered_df)
)
avg_order_value = total_sales / max(orders_count, 1)

overall_sales = df["Sales"].sum()
overall_orders = df["Order ID"].nunique() if "Order ID" in df.columns else len(df)
overall_aov = overall_sales / max(overall_orders, 1)
aov_delta_pct = ((avg_order_value - overall_aov) / overall_aov * 100) if overall_aov else 0.0

sales_share_pct = (total_sales / overall_sales * 100) if overall_sales else 0.0
target_aov = 250.0
aov_vs_target = avg_order_value - target_aov

k1, k2, k3, k4 = st.columns(4)
k1.metric(
    label="Total Sales",
    value=f"${total_sales:,.0f}",
    delta=f"{sales_share_pct:.1f}% of overall sales",
)
k2.metric(
    label="Avg Order Value (AOV)",
    value=f"${avg_order_value:,.2f}",
    delta=f"{aov_delta_pct:+.1f}% vs overall AOV",
)
k3.metric(
    label="AOV vs Target ($250)",
    value=f"${avg_order_value:,.2f}",
    delta=f"${aov_vs_target:+,.2f} vs target",
)
k4.metric(
    label="Unique Orders",
    value=f"{orders_count:,}",
    delta=f"{len(filtered_df):,} line items",
)

st.divider()

# --- Automated Insight Callout ---
top_region_series = filtered_df.groupby("Region")["Sales"].sum()
top_region = top_region_series.idxmax()
top_region_sales = top_region_series.max()
top_region_share = (top_region_sales / total_sales * 100) if total_sales else 0.0

top_subcat_series = filtered_df.groupby("Sub-Category")["Sales"].sum()
top_subcat = top_subcat_series.idxmax()
top_subcat_sales = top_subcat_series.max()

st.info(
    f"💡 **Automated Executive Insight:** Within the selected scope, **{top_region}** leads all regions "
    f"with **${top_region_sales:,.0f}** (**{top_region_share:.1f}%** of filtered revenue), while "
    f"**{top_subcat}** is the top-performing sub-category generating **${top_subcat_sales:,.0f}**."
)

# --- Interactive Plotly Visuals (Trend, Comparison, Drilldown) ---
# 1. Trend: Monthly Sales Over Time
monthly_sales = (
    filtered_df.assign(Month=filtered_df["Order Date"].dt.to_period("M").dt.to_timestamp())
    .groupby("Month", as_index=False)["Sales"]
    .sum()
    .sort_values("Month")
)

fig_trend = px.line(
    monthly_sales,
    x="Month",
    y="Sales",
    markers=True,
    title="📈 Monthly Sales Trend",
    labels={"Month": "Order Month", "Sales": "Sales ($)"},
)
fig_trend.update_layout(hovermode="x unified")
st.plotly_chart(fig_trend, width="stretch")

col_left, col_right = st.columns(2)

# 2. Comparison: Sales by Region & Category
with col_left:
    region_cat_sales = (
        filtered_df.groupby(["Region", "Category"], as_index=False)["Sales"]
        .sum()
        .sort_values("Sales", ascending=False)
    )
    fig_comp = px.bar(
        region_cat_sales,
        x="Region",
        y="Sales",
        color="Category",
        barmode="group",
        title="🏢 Sales Comparison by Region & Category",
        labels={"Sales": "Sales ($)"},
    )
    st.plotly_chart(fig_comp, width="stretch")

# 3. Drilldown / Hierarchy: Category -> Sub-Category -> Segment
with col_right:
    drill_cols = [c for c in ["Category", "Sub-Category", "Segment"] if c in filtered_df.columns]
    fig_drill = px.sunburst(
        filtered_df,
        path=drill_cols,
        values="Sales",
        title="🔍 Sales Drilldown (Click a slice to zoom in)",
    )
    st.plotly_chart(fig_drill, width="stretch")

st.divider()

# --- Filtered CSV Download ---
csv_bytes = filtered_df.to_csv(index=False).encode("utf-8")
st.download_button(
    label="⬇️ Download Filtered Data (CSV)",
    data=csv_bytes,
    file_name="filtered_sales_data.csv",
    mime="text/csv",
)