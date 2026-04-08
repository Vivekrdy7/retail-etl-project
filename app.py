import streamlit as st
import pandas as pd
import os
from extract import extract_data
from transform import transform_data, aggregate_data, calculate_mom_metrics
from load import load_raw, load_cleaned, load_aggregated


# Set page config
st.set_page_config(page_title="Retail Insights Pro", page_icon="🛍️", layout="wide")

# Load CSS
def load_css(file_name):
    if os.path.exists(file_name):
        with open(file_name) as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

load_css("styles.css")

st.title("🛍️ Retail Insights Pro")

# -------------------------------
# SIDEBAR FILTERS
# -------------------------------
st.sidebar.header("🛠️ Pipeline Controls")

uploaded_file = st.sidebar.file_uploader("Upload Sales CSV", type=["csv"])

if uploaded_file:
    raw_df = pd.read_csv(uploaded_file)
    st.session_state["raw_df"] = raw_df

if "clean_df" in st.session_state:
    st.sidebar.markdown("---")
    st.sidebar.header("📅 Global Filters")
    
    df_filter = st.session_state["clean_df"]
    
    # Category Filter
    categories = ["All"] + sorted(df_filter["category"].unique().tolist())
    selected_category = st.sidebar.selectbox("Select Category", categories)
    
    # Store Filter
    stores = ["All"] + sorted(df_filter["store_id"].unique().tolist())
    selected_store = st.sidebar.selectbox("Select Store", stores)
    
    # Apply Filters
    filtered_df = df_filter.copy()
    if selected_category != "All":
        filtered_df = filtered_df[filtered_df["category"] == selected_category]
    if selected_store != "All":
        filtered_df = filtered_df[filtered_df["store_id"] == selected_store]
        
    st.session_state["filtered_df"] = filtered_df

# -------------------------------
# ETL ACTIONS
# -------------------------------
col1, col2 = st.columns(2)

with col1:
    if "raw_df" in st.session_state:
        if st.button("🔄 Transform & Quality Check"):
            clean_df, metrics = transform_data(st.session_state["raw_df"])
            st.session_state["clean_df"] = clean_df
            st.session_state["metrics"] = metrics
            st.rerun()

with col2:
    if "clean_df" in st.session_state:
        if st.button("💾 Load to Database"):
            load_raw(st.session_state["raw_df"])
            load_cleaned(st.session_state["clean_df"])
            
            agg_df, prod_df = aggregate_data(st.session_state["clean_df"])
            load_aggregated(agg_df)
            
            st.session_state["agg_df"] = agg_df
            st.session_state["prod_df"] = prod_df
            st.success("✅ Database sync complete!")

# -------------------------------
# DATA PREVIEWS
# -------------------------------
if "raw_df" in st.session_state:
    with st.expander("📄 View Raw Data"):
        st.dataframe(st.session_state["raw_df"], use_container_width=True)

if "clean_df" in st.session_state:
    with st.expander("🧹 View Cleaned Data"):
        st.dataframe(st.session_state["clean_df"], use_container_width=True)

# -------------------------------
# DASHBOARD SECTIONS
# -------------------------------

# 🔹 1. Data Quality & Health Status
if "metrics" in st.session_state:
    st.subheader("🛡️ Data Health Report")
    m = st.session_state["metrics"]
    
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Original Rows", m["original_rows"])
    c2.metric("Cleaned Rows", m["cleaned_rows"], delta=m["cleaned_rows"] - m["original_rows"], delta_color="inverse")
    c3.metric("Duplicates Fixed", m["duplicates_removed"])
    c4.metric("Invalid Records", m["null_prices_removed"] + m["negative_quantities_removed"] + m["invalid_dates_removed"])
    c5.metric("Schema Violations", m["schema_violations"])


# 🔹 2. Main Analytics
if "filtered_df" in st.session_state:
    df = st.session_state["filtered_df"]
    
    st.markdown("---")
    st.subheader("📊 Performance Analytics")
    
    # High-level Metrics
    m1, m2, m3 = st.columns(3)
    
    # Calculate MoM Growth
    _, growth = calculate_mom_metrics(df)
    
    total_sales = df["total_amount"].sum()
    avg_order = df["total_amount"].mean() if not df.empty else 0
    total_qty = df["quantity"].sum()
    
    m1.metric("Total Revenue", f"${total_sales:,.2f}", delta=f"{growth:+.1f}% MoM" if growth != 0 else None)

    m2.metric("Average Order Value", f"${avg_order:,.2f}")
    m3.metric("Total items Sold", f"{total_qty:,}")

    
    st.markdown("###")
    
    # Charts
    tab1, tab2, tab3 = st.tabs(["Store Performance", "Category Trends", "Top Products"])
    
    with tab1:
        st.subheader("🏬 Sales by Store")
        store_sales = df.groupby("store_id")["total_amount"].sum()
        st.bar_chart(store_sales)
        
    with tab2:
        st.subheader("📦 Sales by Category")
        cat_sales = df.groupby("category")["total_amount"].sum()
        st.area_chart(cat_sales)
        
    with tab3:
        st.subheader("🏆 Top 10 Selling Products")
        top_prods = df.groupby(["product_id", "category"])["total_amount"].sum().reset_index()
        top_prods = top_prods.sort_values(by="total_amount", ascending=False).head(10)
        st.dataframe(top_prods, use_container_width=True)

    # 🔹 3. Export Data
    st.markdown("---")
    st.subheader("📥 Export Reports")
    csv = df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="Download Cleaned Data as CSV",
        data=csv,
        file_name='cleaned_sales_report.csv',
        mime='text/csv',
    )
else:
    if "raw_df" not in st.session_state:
        st.info("👋 Welcome! Please upload a CSV file in the sidebar to begin the ETL process.")
    elif "clean_df" not in st.session_state:
        st.info("⚡ Data uploaded. Click 'Transform & Quality Check' to process.")