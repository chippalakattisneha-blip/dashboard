import streamlit as st
import plotly.express as px
from utils.filters import render_sidebar_filters
from utils import charts

st.title("🧱 Polymer Materials Catalog Dashboard")
st.markdown("---")

# Retrieve raw data from session state
if "raw_data" not in st.session_state:
    st.warning("Data not loaded. Please run the main app.")
    st.stop()

raw_data = st.session_state["raw_data"]

# Filter data
filtered_data = render_sidebar_filters(raw_data)
df_materials = filtered_data["materials"]
df_regions = filtered_data["regions"]
df_customers = filtered_data["customers"]

if df_materials.empty:
    st.info("No materials catalog records match the selected filter criteria.")
    st.stop()

# Download button
csv_data = df_materials.to_csv(index=False).encode('utf-8')
st.download_button(
    label="📥 Download Filtered Materials Catalog (CSV)",
    data=csv_data,
    file_name="filtered_materials.csv",
    mime="text/csv"
)
st.markdown(" ")

# Row 1: Interactive Sankey Flow Diagram (Full Width)
st.subheader("⛓️ Interactive Supply Flow Network")
with st.spinner("Building interactive Sankey supply flow..."):
    fig_sankey = charts.plot_material_flow_sankey(df_materials, df_customers)
    st.plotly_chart(fig_sankey, use_container_width=True)
st.markdown("---")

# Row 2: Side-by-Side Charts
col1, col2 = st.columns(2)
with col1:
    st.subheader("🧱 Catalog Listing Density by Polymer Type")
    with st.spinner("Analyzing material listings..."):
        fig_freq = charts.plot_material_frequency(df_materials)
        st.plotly_chart(fig_freq, use_container_width=True)

with col2:
    st.subheader("🥧 Material Category Distribution")
    with st.spinner("Analyzing material categories..."):
        fig_cat = charts.plot_material_category_share(df_materials)
        st.plotly_chart(fig_cat, use_container_width=True)
st.markdown("---")

# Row 3: Regional Diversity (Stacked Bar) & Catalog Availability (Treemap)
col3, col4 = st.columns(2)
with col3:
    st.subheader("🌐 Material Diversity by Region")
    with st.spinner("Comparing regional material cataloging..."):
        fig_reg = charts.plot_materials_by_region(df_regions)
        st.plotly_chart(fig_reg, use_container_width=True)

with col4:
    st.subheader("🌳 Polymer Catalog Availability Map")
    with st.spinner("Building catalog treemap..."):
        # Plotly Express Treemap for material availability
        fig_tree = px.treemap(
            df_materials,
            path=["Category", "Material", "Grade"],
            title="Polymer Availability Tree (Category ➔ Material ➔ Grade)",
            color_discrete_sequence=px.colors.qualitative.Pastel
        )
        charts.update_fig_layout(fig_tree)
        st.plotly_chart(fig_tree, use_container_width=True)
