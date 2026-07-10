import streamlit as st
import plotly.express as px
from utils.filters import render_sidebar_filters
from utils import charts

st.title("🏭 Manufacturer Intelligence Dashboard")
st.markdown("---")

# Retrieve raw data from session state
if "raw_data" not in st.session_state:
    st.warning("Data not loaded. Please run the main app.")
    st.stop()

raw_data = st.session_state["raw_data"]

# Filter data
filtered_data = render_sidebar_filters(raw_data)
df_manufacturers = filtered_data["manufacturers"]
df_materials = filtered_data["materials"]

if df_manufacturers.empty:
    st.info("No manufacturer records match the selected filter criteria.")
    st.stop()

# Download button
csv_data = df_manufacturers.to_csv(index=False).encode('utf-8')
st.download_button(
    label="📥 Download Filtered Manufacturers Dataset (CSV)",
    data=csv_data,
    file_name="filtered_manufacturers.csv",
    mime="text/csv"
)
st.markdown(" ")

# Row 1: Sunburst & Treemap Portfolio Architectures (Wide and visual)
col1, col2 = st.columns(2)
with col1:
    st.subheader("🌀 Manufacturer Portfolio Hierarchies (Sunburst)")
    with st.spinner("Analyzing manufacturer hierarchies..."):
        fig_sun = charts.plot_manufacturer_sunburst(df_materials)
        st.plotly_chart(fig_sun, use_container_width=True)

with col2:
    st.subheader("🌳 Manufacturer Geographic Capacity (Treemap)")
    with st.spinner("Building manufacturer treemaps..."):
        fig_tree = charts.plot_manufacturer_treemap(df_materials)
        st.plotly_chart(fig_tree, use_container_width=True)
st.markdown("---")

# Row 2: Top manufacturers (Bar) & Headquarters presence (Map)
col3, col4 = st.columns(2)
with col3:
    st.subheader("🏭 Manufacturer Catalog Volume")
    with st.spinner("Calculating top manufacturers..."):
        fig_top = charts.plot_top_manufacturers(df_materials)
        st.plotly_chart(fig_top, use_container_width=True)

with col4:
    st.subheader("🗺️ Geographic Presence of Manufacturer Listings")
    with st.spinner("Mapping manufacturer countries..."):
        fig_map = charts.plot_geographic_presence(df_manufacturers)
        st.plotly_chart(fig_map, use_container_width=True)
st.markdown("---")

# Row 3: Pricing comparisons (Bar) & Country shares (Pie)
col5, col6 = st.columns(2)
with col5:
    st.subheader("💰 Price Comparison by Manufacturer")
    with st.spinner("Calculating average pricing by manufacturer..."):
        # Sort and take top 15 manufacturers to avoid layout overflow
        df_sorted = df_manufacturers.sort_values("Average Price", ascending=False).head(15)
        fig_price = px.bar(
            df_sorted,
            x="Average Price",
            y="Manufacturer",
            orientation="h",
            labels={"Average Price": "Average Price (USD/MT)"},
            title="Average Sourcing Price by Manufacturer",
            color="Average Price",
            color_continuous_scale="Tealgrn"
        )
        fig_price.update_layout(coloraxis_showscale=False)
        charts.update_fig_layout(fig_price)
        st.plotly_chart(fig_price, use_container_width=True)

with col6:
    st.subheader("🥧 Manufacturer Share by Listing Country")
    with st.spinner("Calculating country listings share..."):
        fig_pie = px.pie(
            df_manufacturers,
            values="Listing Count",
            names="Country",
            title="Distribution of Manufacturer Catalog Listings",
            color_discrete_sequence=charts.COLORS,
            hole=0.4
        )
        fig_pie.update_traces(textposition='inside', textinfo='percent+label')
        charts.update_fig_layout(fig_pie)
        st.plotly_chart(fig_pie, use_container_width=True)
