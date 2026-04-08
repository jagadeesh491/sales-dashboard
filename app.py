import streamlit as st
import pandas as pd
import plotly.express as px
import base64

def set_bg():
    with open("bg.jpg", "rb") as f:
        data = base64.b64encode(f.read()).decode()

    st.markdown(f"""
    <style>
    .stApp {{
        background-image: url("data:image/jpg;base64,{data}");
        background-size: cover;
        background-position: center;
    }}
    </style>
    """, unsafe_allow_html=True)

set_bg()

#style file css
def load_css(file_name):
    with open(file_name) as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# Page configuration
st.set_page_config(page_title="Sales Dashboard", page_icon="📊", layout="wide")
#load css
load_css('style.css')

# Load data
df = pd.read_csv("sales_data.csv")
df["Order Date"] = pd.to_datetime(df["Order Date"])
df["Month"] = df["Order Date"].dt.strftime("%Y-%m")

# Sidebar
st.sidebar.title("📌 Filter Dashboard")

region_filter = st.sidebar.multiselect(
    "Select Region",
    options=df["Region"].unique(),
    default=df["Region"].unique()
)

category_filter = st.sidebar.multiselect(
    "Select Category",
    options=df["Category"].unique(),
    default=df["Category"].unique()
)

product_filter = st.sidebar.multiselect(
    "Select Product",
    options=df["Product"].unique(),
    default=df["Product"].unique()
)

filtered_df = df[
    (df["Region"].isin(region_filter)) &
    (df["Category"].isin(category_filter)) &
    (df["Product"].isin(product_filter))
]

if filtered_df.empty:
    st.warning("No data available for selected filters.")
    st.stop()

# Custom heading
st.markdown('<div class="main-title">📊 Sales Analytics Dashboard</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">Interactive dashboard using Python, Streamlit, and Plotly</div>', unsafe_allow_html=True)

st.markdown("---")

# KPI Cards
total_sales = filtered_df["Sales"].sum()
total_profit = filtered_df["Profit"].sum()
total_orders = filtered_df.shape[0]
avg_sales = filtered_df["Sales"].mean()

col1, col2, col3, col4 = st.columns(4)

col1.metric("💰 Total Sales", f"₹{total_sales:,.0f}")
col2.metric("📈 Total Profit", f"₹{total_profit:,.0f}")
col3.metric("📦 Total Orders", total_orders)
col4.metric("📊 Avg Sales", f"₹{avg_sales:,.0f}")

st.markdown("---")

# Row 1
col1, col2 = st.columns(2)

with col1:
    sales_by_region = filtered_df.groupby("Region", as_index=False)["Sales"].sum()
    fig_region = px.bar(
        sales_by_region,
        x="Region",
        y="Sales",
        title="Sales by Region",
        text_auto=True
    )
    st.plotly_chart(fig_region, use_container_width=True)

with col2:
    sales_by_category = filtered_df.groupby("Category", as_index=False)["Sales"].sum()
    fig_category = px.pie(
        sales_by_category,
        names="Category",
        values="Sales",
        title="Sales by Category",
        hole=0.4
    )
    st.plotly_chart(fig_category, use_container_width=True)

# Row 2
col3, col4 = st.columns(2)

with col3:
    sales_by_product = filtered_df.groupby("Product", as_index=False)["Sales"].sum().sort_values(by="Sales", ascending=False)
    fig_product = px.bar(
        sales_by_product,
        x="Product",
        y="Sales",
        title="Sales by Product",
        text_auto=True
    )
    fig_product.update_layout(xaxis_tickangle=-45)
    st.plotly_chart(fig_product, use_container_width=True)

with col4:
    sales_by_date = filtered_df.groupby("Order Date", as_index=False)["Sales"].sum()
    fig_date = px.line(
        sales_by_date,
        x="Order Date",
        y="Sales",
        markers=True,
        title="Sales by Order Date"
    )
    st.plotly_chart(fig_date, use_container_width=True)

# Scatter Plot
st.subheader("Scatter Plot: Region, Product, and High Sales")

fig_scatter = px.scatter(
    filtered_df,
    x="Region",
    y="Sales",
    size="Profit",
    color="Product",
    hover_data=["Category", "Order Date"],
    title="Which Region Has High Sales by Product?"
)
st.plotly_chart(fig_scatter, use_container_width=True)

# Monthly trend
monthly_sales = filtered_df.groupby("Month", as_index=False)["Sales"].sum()
fig_month = px.area(
    monthly_sales,
    x="Month",
    y="Sales",
    title="Monthly Sales Trend"
)
st.plotly_chart(fig_month, use_container_width=True)

# Top 5 products
st.subheader("Top 5 Products by Sales")
top_products = filtered_df.groupby("Product", as_index=False)["Sales"].sum().sort_values(by="Sales", ascending=False).head(5)
st.dataframe(top_products, use_container_width=True)

# Full table
st.subheader("Filtered Sales Data")
st.dataframe(filtered_df, use_container_width=True)

fig_region.update_layout(
    paper_bgcolor="white",
    plot_bgcolor="white",
    font=dict(color="#111827"),
    title_font=dict(size=20)
)