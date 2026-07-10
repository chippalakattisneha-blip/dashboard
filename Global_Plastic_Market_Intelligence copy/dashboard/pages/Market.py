import streamlit as st
import plotly.express as px
import pandas as pd
from utils.filters import render_sidebar_filters
from utils import charts

st.title("🌐 Market Activity & Intelligence Dashboard")
st.markdown("---")

# Retrieve raw data from session state
if "raw_data" not in st.session_state:
    st.warning("Data not loaded. Please run the main app.")
    st.stop()

raw_data = st.session_state["raw_data"]

# Filter data
filtered_data = render_sidebar_filters(raw_data)
df_market = filtered_data["market"]
df_competitors = filtered_data["competitors"]
df_manufacturers = filtered_data["manufacturers"]
df_materials = filtered_data["materials"]

if df_market.empty:
    st.info("No market activity records match the selected filter criteria.")
    st.stop()

# Download button
csv_data = df_market.to_csv(index=False).encode('utf-8')
st.download_button(
    label="📥 Download Filtered Market Activity Dataset (CSV)",
    data=csv_data,
    file_name="filtered_market_activity.csv",
    mime="text/csv"
)
st.markdown(" ")

# Row 1: Regional Activity Area (Wide) & Overall Volume Growth (Line)
col1, col2 = st.columns(2)
with col1:
    st.subheader("📈 Regional Activity volume Trends")
    with st.spinner("Plotting regional activity area..."):
        fig_area = charts.plot_market_activity_area(df_market)
        st.plotly_chart(fig_area, use_container_width=True)

with col2:
    st.subheader("📅 Total Market Volume Demand Trend")
    with st.spinner("Calculating total demand..."):
        df_total = df_market.groupby("Date")["Volume Demanded (MT)"].sum().reset_index()
        fig_total = px.line(
            df_total,
            x="Date",
            y="Volume Demanded (MT)",
            title="Total Polymer Volume Demanded Over Time (MT)",
            color_discrete_sequence=["#636EFA"]
        )
        fig_total.update_traces(mode="lines+markers", marker=dict(size=6))
        charts.update_fig_layout(fig_total)
        st.plotly_chart(fig_total, use_container_width=True)
st.markdown("---")

# Row 2: Active Countries (Bar) & Price Heatmap (Heatmap)
col3, col4 = st.columns(2)
with col3:
    st.subheader("🏆 Most Active Countries")
    with st.spinner("Calculating country activity..."):
        df_country = df_market.groupby("Country")["Activity Score"].sum().sort_values(ascending=True).reset_index().tail(10)
        fig_country = px.bar(
            df_country,
            x="Activity Score",
            y="Country",
            orientation="h",
            title="Top 10 Countries by Market Activity Score",
            color="Activity Score",
            color_continuous_scale="Purples"
        )
        fig_country.update_layout(coloraxis_showscale=False)
        charts.update_fig_layout(fig_country)
        st.plotly_chart(fig_country, use_container_width=True)

with col4:
    st.subheader("🌡️ Market Pricing Heatmap")
    with st.spinner("Plotting regional price matrix..."):
        fig_heat = charts.plot_market_price_heatmap(df_market)
        st.plotly_chart(fig_heat, use_container_width=True)
st.markdown("---")

# Row 3: Growth Indicators - Materials, Manufacturers & Competitors entering the market
st.subheader("🚀 Market Expansion & New Entrants (Cumulative Growth)")
col5, col6, col7 = st.columns(3)

with col5:
    st.markdown("#### New Polymers Cataloged")
    if not df_materials.empty:
        df_sorted_m = df_materials.sort_values("Date Cataloged")
        df_sorted_m["Count"] = 1
        df_sorted_m["Cumulative Polymers"] = df_sorted_m["Count"].cumsum()
        fig_new_m = px.line(
            df_sorted_m,
            x="Date Cataloged",
            y="Cumulative Polymers",
            title="Materials Registered Over Time",
            color_discrete_sequence=["#00CC96"]
        )
        charts.update_fig_layout(fig_new_m)
        st.plotly_chart(fig_new_m, use_container_width=True)
    else:
        st.info("No materials data available.")

with col6:
    st.markdown("#### New Manufacturers Registered")
    if not df_manufacturers.empty:
        df_sorted_mfg = df_manufacturers.sort_values("Date Added")
        df_sorted_mfg["Count"] = 1
        df_sorted_mfg["Cumulative Manufacturers"] = df_sorted_mfg["Count"].cumsum()
        fig_new_mfg = px.line(
            df_sorted_mfg,
            x="Date Added",
            y="Cumulative Manufacturers",
            title="Manufacturers Added Over Time",
            color_discrete_sequence=["#AB63FA"]
        )
        charts.update_fig_layout(fig_new_mfg)
        st.plotly_chart(fig_new_mfg, use_container_width=True)
    else:
        st.info("No manufacturer data available.")

with col7:
    st.markdown("#### New Competitors Listed")
    if not df_competitors.empty:
        df_sorted_c = df_competitors.sort_values("Date Added")
        df_sorted_c["Count"] = 1
        df_sorted_c["Cumulative Competitors"] = df_sorted_c["Count"].cumsum()
        fig_new_c = px.line(
            df_sorted_c,
            x="Date Added",
            y="Cumulative Competitors",
            title="Competitors Active Over Time",
            color_discrete_sequence=["#EF553B"]
        )
        charts.update_fig_layout(fig_new_c)
        st.plotly_chart(fig_new_c, use_container_width=True)
    else:
        st.info("No competitor data available.")
