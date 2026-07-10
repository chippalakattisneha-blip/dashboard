import streamlit as st
from utils.filters import render_sidebar_filters
from utils import charts

st.title("⚔️ Competitor Intelligence Dashboard")
st.markdown("---")

# Retrieve raw data from session state
if "raw_data" not in st.session_state:
    st.warning("Data not loaded. Please run the main app.")
    st.stop()

raw_data = st.session_state["raw_data"]

# Filter data
filtered_data = render_sidebar_filters(raw_data)
df_competitors = filtered_data["competitors"]
df_prices = filtered_data["prices"]

if df_competitors.empty:
    st.info("No competitor records match the selected filter criteria.")
    st.stop()

# Download button
csv_data = df_competitors.to_csv(index=False).encode('utf-8')
st.download_button(
    label="📥 Download Filtered Competitor Dataset (CSV)",
    data=csv_data,
    file_name="filtered_competitors.csv",
    mime="text/csv"
)
st.markdown(" ")

# Row 1: Top Competitors & Market Share
col1, col2 = st.columns(2)
with col1:
    st.subheader("🏆 Competitor Listing Volume")
    with st.spinner("Analyzing top competitors..."):
        fig_top = charts.plot_top_competitors(df_competitors)
        st.plotly_chart(fig_top, use_container_width=True)

with col2:
    st.subheader("🍰 Share of Competitor Listings")
    with st.spinner("Calculating market shares..."):
        fig_share = charts.plot_competitor_market_share(df_competitors)
        st.plotly_chart(fig_share, use_container_width=True)
st.markdown("---")

# Row 2: Map Presence (Wide)
st.subheader("🗺️ Global Presence of Competitors")
with st.spinner("Plotting geographic presence..."):
    fig_map = charts.plot_geographic_presence(df_competitors)
    st.plotly_chart(fig_map, use_container_width=True)
st.markdown("---")

# Row 3: Portfolio stacked and price comparisons
col3, col4 = st.columns(2)
with col3:
    st.subheader("🧱 Competitor Polymer Portfolios")
    with st.spinner("Analyzing product portfolios..."):
        fig_port = charts.plot_competitor_material_distribution(df_competitors)
        st.plotly_chart(fig_port, use_container_width=True)

with col4:
    st.subheader("🛒 Pricing Comparison by Channel")
    with st.spinner("Comparing prices by channel..."):
        fig_prices = charts.plot_competitor_price_comparison(df_prices)
        st.plotly_chart(fig_prices, use_container_width=True)
