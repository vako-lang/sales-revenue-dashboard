import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="Sales Dashboard", layout="wide")
st.title("📊 Sales & Revenue Analysis Dashboard")

# ── Sidebar filters ──────────────────────────────────────────
st.sidebar.header("Filters")
uploaded = st.sidebar.file_uploader("Import CSV or Excel", type=["csv", "xlsx", "xls"])

# ── Load data (sample or uploaded) ───────────────────────────
@st.cache_data
def sample_data():
    import numpy as np
    np.random.seed(42)
    months = pd.date_range("2024-01-01", periods=12, freq="MS")
    products = ["ProX Laptop", "AirBud Pro", "SmartWatch", "Canvas Sneaker", "HomePod Mini"]
    regions  = ["North", "South", "East", "West"]
    categories = ["Electronics", "Electronics", "Electronics", "Apparel", "Home"]
    rows = []
    for m in months:
        for p, c in zip(products, categories):
            for r in regions:
                units = np.random.randint(50, 300)
                price = np.random.uniform(80, 900)
                rows.append({"Date": m, "Product": p, "Category": c,
                              "Region": r, "Units": units,
                              "Revenue": round(units * price, 2)})
    return pd.DataFrame(rows)

if uploaded:
    try:
        df = pd.read_csv(uploaded) if uploaded.name.endswith(".csv") else pd.read_excel(uploaded)
        st.sidebar.success(f"Loaded {len(df):,} rows")
    except Exception as e:
        st.sidebar.error(f"Error: {e}")
        df = sample_data()
else:
    df = sample_data()
    st.sidebar.info("Using sample data. Upload your file above.")

# ── Ensure Date column ────────────────────────────────────────
date_col = next((c for c in df.columns if "date" in c.lower()), None)
if date_col:
    df[date_col] = pd.to_datetime(df[date_col], errors="coerce")
    df["Month"] = df[date_col].dt.to_period("M").astype(str)

# ── Sidebar slicers ───────────────────────────────────────────
if "Region" in df.columns:
    regions = st.sidebar.multiselect("Region", df["Region"].unique(), default=list(df["Region"].unique()))
    df = df[df["Region"].isin(regions)]

if "Category" in df.columns:
    cats = st.sidebar.multiselect("Category", df["Category"].unique(), default=list(df["Category"].unique()))
    df = df[df["Category"].isin(cats)]

# ── KPI Cards ─────────────────────────────────────────────────
rev_col = next((c for c in df.columns if "revenue" in c.lower() or "sales" in c.lower() or "amount" in c.lower()), None)
unit_col = next((c for c in df.columns if "unit" in c.lower() or "qty" in c.lower()), None)

total_rev  = df[rev_col].sum()   if rev_col  else 0
total_units= df[unit_col].sum()  if unit_col else len(df)
avg_order  = total_rev / len(df) if len(df)  else 0

k1, k2, k3, k4 = st.columns(4)
k1.metric("💰 Total Revenue",   f"${total_rev:,.0f}")
k2.metric("🛒 Total Orders",    f"{len(df):,}")
k3.metric("📦 Units Sold",      f"{int(total_units):,}" if unit_col else "N/A")
k4.metric("💵 Avg Order Value", f"${avg_order:,.2f}")

st.divider()

# ── Charts row 1 ──────────────────────────────────────────────
c1, c2 = st.columns(2)

with c1:
    st.subheader("Monthly Revenue Trend")
    if rev_col and "Month" in df.columns:
        trend = df.groupby("Month")[rev_col].sum().reset_index()
        fig = px.bar(trend, x="Month", y=rev_col, color_discrete_sequence=["#378ADD"])
        fig.update_layout(margin=dict(t=10,b=0), xaxis_title="", yaxis_title="Revenue ($)")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Need a Date and Revenue column for this chart.")

with c2:
    st.subheader("Revenue by Category")
    if rev_col and "Category" in df.columns:
        cat_df = df.groupby("Category")[rev_col].sum().reset_index()
        fig = px.pie(cat_df, names="Category", values=rev_col, hole=0.55,
                     color_discrete_sequence=px.colors.qualitative.Set2)
        fig.update_layout(margin=dict(t=10,b=0))
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Need Category and Revenue columns.")

# ── Charts row 2 ──────────────────────────────────────────────
c3, c4 = st.columns(2)

with c3:
    st.subheader("Revenue by Region")
    if rev_col and "Region" in df.columns:
        reg_df = df.groupby("Region")[rev_col].sum().reset_index().sort_values(rev_col)
        fig = px.bar(reg_df, x=rev_col, y="Region", orientation="h",
                     color_discrete_sequence=["#639922"])
        fig.update_layout(margin=dict(t=10,b=0), xaxis_title="Revenue ($)", yaxis_title="")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Need Region and Revenue columns.")

with c4:
    st.subheader("Top 10 Products")
    if rev_col and "Product" in df.columns:
        top = df.groupby("Product")[rev_col].sum().nlargest(10).reset_index()
        fig = px.bar(top, x=rev_col, y="Product", orientation="h",
                     color_discrete_sequence=["#D4537E"])
        fig.update_layout(margin=dict(t=10,b=0), xaxis_title="Revenue ($)", yaxis_title="")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Need Product and Revenue columns.")

# ── Raw data table ────────────────────────────────────────────
st.divider()
with st.expander("📋 View raw data"):
    st.dataframe(df, use_container_width=True)
    csv = df.to_csv(index=False).encode()
    st.download_button("⬇ Download filtered data as CSV", csv, "filtered_data.csv", "text/csv")