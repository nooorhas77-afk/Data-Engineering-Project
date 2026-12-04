import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

# ==========================================
# Page Configuration
# ==========================================

st.set_page_config(
    page_title="LUMA | Beauty Analytics",
    page_icon="🌸",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# Custom Design
# ==========================================

st.markdown("""
<style>

.stApp {
    background-color: #FAF7F4;
    color: #493B38;
}

[data-testid="stSidebar"] {
    background-color: #F0E3DF;
}

[data-testid="stMetric"] {
    background-color: #FFFFFF;
    border: 1px solid #EADBD6;
    border-radius: 18px;
    padding: 20px;
    box-shadow: 0 4px 12px rgba(90,60,50,0.06);
}

[data-testid="stMetricLabel"] {
    color: #8B6B65;
}

[data-testid="stMetricValue"] {
    color: #493B38;
    font-size: 28px;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

h1, h2, h3 {
    color: #493B38;
}

.luma-header {
    background: linear-gradient(120deg, #E8C5C5, #F3E5DB);
    padding: 35px;
    border-radius: 22px;
    margin-bottom: 25px;
}

.luma-title {
    font-size: 48px;
    font-weight: 700;
    letter-spacing: 8px;
    color: #654743;
}

.luma-subtitle {
    font-size: 20px;
    color: #795C56;
}

</style>
""", unsafe_allow_html=True)

# ==========================================
# Database Connection
# ==========================================

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "warehouse.db"

with sqlite3.connect(DB_PATH) as conn:

    df = pd.read_sql_query(
        "SELECT * FROM sales", conn
    )

    conversion = pd.read_sql_query("""
        SELECT
            COUNT(DISTINCT v.customer_id) AS total_visitors,
            COUNT(DISTINCT s.customer_id) AS converted_visitors,
            ROUND(
                100.0 * COUNT(DISTINCT s.customer_id) /
                NULLIF(COUNT(DISTINCT v.customer_id), 0), 2
            ) AS conversion_rate
        FROM visitors v
        LEFT JOIN sales s
        ON v.customer_id = s.customer_id
    """, conn)

df["order_date"] = pd.to_datetime(df["order_date"])

# ==========================================
# Header
# ==========================================

st.markdown("""
<div class="luma-header">
    <div class="luma-title">LUMA</div>
    <div class="luma-subtitle">
        Beauty & Care | Analytics Dashboard
    </div>
    <p>Sales Performance and Customer Insights</p>
</div>
""", unsafe_allow_html=True)

# ==========================================
# Sidebar Filters
# ==========================================

st.sidebar.title("LUMA")
st.sidebar.caption("Analytics Control Panel")
st.sidebar.divider()

st.sidebar.header("Filters")

regions = st.sidebar.multiselect(
    "Region",
    options=sorted(df["region"].unique()),
    default=sorted(df["region"].unique())
)

categories = st.sidebar.multiselect(
    "Product Category",
    options=sorted(df["category_name"].unique()),
    default=sorted(df["category_name"].unique())
)

date_range = st.sidebar.date_input(
    "Date Range",
    value=(
        df["order_date"].min().date(),
        df["order_date"].max().date()
    ),
    min_value=df["order_date"].min().date(),
    max_value=df["order_date"].max().date()
)

if len(date_range) != 2:
    st.info("Please select a start and end date.")
    st.stop()

start_date, end_date = date_range

filtered_df = df[
    (df["region"].isin(regions)) &
    (df["category_name"].isin(categories)) &
    (df["order_date"].dt.date >= start_date) &
    (df["order_date"].dt.date <= end_date)
]

st.sidebar.divider()
st.sidebar.caption("Luma Store — Data Engineering Project")

# ==========================================
# Business KPIs
# ==========================================

st.subheader("Business Overview")

rate = conversion["conversion_rate"].iloc[0]

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Revenue (SAR)",
    f"{filtered_df['total_amount'].sum():,.2f}"
)

col2.metric(
    "Total Orders",
    f"{filtered_df['order_id'].nunique():,}"
)

col3.metric(
    "Total Customers",
    filtered_df["customer_id"].nunique()
)

col4.metric(
    "Overall Conversion",
    f"{rate:.1f}%" if pd.notna(rate) else "N/A"
)

st.caption(
    "Overall conversion is calculated across all recorded "
    "visitors and is independent of the selected filters."
)

if filtered_df.empty:
    st.warning("No sales match the selected filters.")

# ==========================================
# Chart Design
# ==========================================

def style_chart(fig, height=350):

    fig.update_layout(
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(
            family="Arial",
            color="#654743"
        ),
        height=height,
        margin=dict(l=25, r=25, t=60, b=30),
        title_font_size=19
    )

    fig.update_xaxes(
        gridcolor="#F0E8E4"
    )

    fig.update_yaxes(
        gridcolor="#F0E8E4"
    )

    return fig

# ==========================================
# Daily Revenue
# ==========================================

st.divider()
st.subheader("Sales Performance")

daily_revenue = (
    filtered_df.groupby(
        filtered_df["order_date"].dt.date
    )["total_amount"]
    .sum()
    .reset_index()
)

fig1 = px.area(
    daily_revenue,
    x="order_date",
    y="total_amount",
    title="Daily Revenue",
    labels={
        "order_date": "Date",
        "total_amount": "Revenue (SAR)"
    },
    color_discrete_sequence=["#B76E79"]
)

fig1.update_traces(
    line=dict(width=2),
    fillcolor="rgba(183,110,121,0.18)"
)

st.plotly_chart(
    style_chart(fig1),
    use_container_width=True
)

# ==========================================
# Top-Selling Categories
# ==========================================

category_sales = (
    filtered_df.groupby("category_name")
    ["quantity"]
    .sum()
    .reset_index()
    .sort_values("quantity")
)

fig2 = px.bar(
    category_sales,
    x="quantity",
    y="category_name",
    orientation="h",
    text="quantity",
    title="Top-Selling Categories",
    labels={
        "quantity": "Units Sold",
        "category_name": "Category"
    },
    color_discrete_sequence=["#C88F98"]
)

fig2.update_traces(
    textposition="auto"
)

# ==========================================
# Regional Analysis
# ==========================================

known_regions = filtered_df[
    filtered_df["region"] != "Unknown"
]

unknown_regions = filtered_df[
    filtered_df["region"] == "Unknown"
]

regional_sales = (
    known_regions.groupby("region")
    ["total_amount"]
    .sum()
    .reset_index()
    .sort_values("total_amount")
)

fig3 = px.bar(
    regional_sales,
    x="total_amount",
    y="region",
    orientation="h",
    text="total_amount",
    title="Revenue by Region",
    labels={
        "total_amount": "Revenue (SAR)",
        "region": "Region"
    },
    color_discrete_sequence=["#B69A83"]
)

fig3.update_traces(
    texttemplate="%{x:,.0f}",
    textposition="auto"
)

left, right = st.columns(2)

with left:
    st.plotly_chart(
        style_chart(fig2),
        use_container_width=True
    )

with right:
    st.plotly_chart(
        style_chart(fig3),
        use_container_width=True
    )

    if not unknown_regions.empty:
        st.caption(
            f"Unassigned region revenue: "
            f"SAR {unknown_regions['total_amount'].sum():,.2f}. "
            "Included in total revenue but excluded "
            "from the geographic chart."
        )

# ==========================================
# Customer Conversion
# ==========================================

st.divider()
st.subheader("Customer Insights")

visitors = int(
    conversion["total_visitors"].iloc[0]
)

buyers = int(
    conversion["converted_visitors"].iloc[0]
)

non_buyers = visitors - buyers

fig4 = go.Figure(
    go.Pie(
        labels=[
            "Converted Visitors",
            "Non-converted Visitors"
        ],
        values=[buyers, non_buyers],
        hole=0.75,
        marker=dict(
            colors=["#B76E79", "#EADBD6"]
        ),
        textinfo="none"
    )
)

fig4.update_layout(
    title="Overall Visitor Conversion",
    annotations=[
        dict(
            text=f"{rate:.1f}%" if pd.notna(rate) else "N/A",
            x=0.5,
            y=0.5,
            font_size=30,
            showarrow=False
        )
    ]
)

left, right = st.columns(2)

with left:
    st.plotly_chart(
        style_chart(fig4),
        use_container_width=True
    )

with right:

    st.metric("Total Visitors", visitors)
    st.metric("Converted Visitors", buyers)
    st.metric("Non-converted Visitors", non_buyers)

    st.caption(
        "These metrics represent the entire dataset."
    )

    if visitors > 0 and buyers == visitors:
        st.info(
            "The conversion rate is 100% because all "
            "recorded visitors in the synthetic dataset "
            "have purchase records."
        )

# ==========================================
# Footer
# ==========================================

st.divider()

st.markdown("""
<div style="text-align:center; color:#9B7E75;">
    LUMA | Beauty & Care Analytics
    <br>
    Data Engineering Project
</div>
""", unsafe_allow_html=True)