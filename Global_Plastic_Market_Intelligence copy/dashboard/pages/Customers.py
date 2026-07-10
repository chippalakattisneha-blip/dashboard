import streamlit as st
from utils.filters import render_sidebar_filters
from utils import charts

st.title("👥 Customer & Demand Intelligence Dashboard")
st.markdown("---")

# Retrieve raw data from session state
if "raw_data" not in st.session_state:
    st.warning("Data not loaded. Please run the main app.")
    st.stop()

raw_data = st.session_state["raw_data"]

# Filter data
filtered_data = render_sidebar_filters(raw_data)
df_customers = filtered_data["customers"]

if df_customers.empty:
    st.info("No customer or RFQ records match the selected filter criteria.")
    st.stop()

# Download button
csv_data = df_customers.to_csv(index=False).encode('utf-8')
st.download_button(
    label="📥 Download Filtered Customers RFQ Dataset (CSV)",
    data=csv_data,
    file_name="filtered_customers.csv",
    mime="text/csv"
)
st.markdown(" ")

# Row 1: Time Series Demand Growth (Full Width)
st.subheader("📈 Cumulative Volume Demand Growth Over Time")
with st.spinner("Analyzing demand growth..."):
    fig_growth = charts.plot_customer_growth(df_customers)
    st.plotly_chart(fig_growth, use_container_width=True)
st.markdown("---")

# Row 2: Side-by-Side Charts
col1, col2 = st.columns(2)
with col1:
    st.subheader("💼 Customer Demand Volume by Industry")
    with st.spinner("Calculating industry demand..."):
        fig_ind = charts.plot_customer_industries(df_customers)
        st.plotly_chart(fig_ind, use_container_width=True)

with col2:
    st.subheader("🍕 Request Share by Industry")
    with st.spinner("Calculating request shares..."):
        fig_share = charts.plot_customer_industry_share(df_customers)
        st.plotly_chart(fig_share, use_container_width=True)
st.markdown("---")

# Row 3: Map Presence (Wide)
st.subheader("🗺️ Geographic Distribution of Buyer Requests")
with st.spinner("Mapping buyer countries..."):
    fig_map = charts.plot_geographic_presence(df_customers)
    st.plotly_chart(fig_map, use_container_width=True)
st.markdown("---")

# Row 4: Heatmap (Full Width)
st.subheader("🌡️ Demand Heatmap: Polymer vs Buying Industry")
with st.spinner("Plotting demand heatmap..."):
    fig_heat = charts.plot_customer_demand_heatmap(df_customers)
    st.plotly_chart(fig_heat, use_container_width=True)
