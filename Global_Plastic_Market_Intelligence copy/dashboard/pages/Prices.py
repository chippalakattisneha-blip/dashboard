import streamlit as st
from utils.filters import render_sidebar_filters
from utils import charts

st.title("💰 Polymer Pricing Intelligence Dashboard")
st.markdown("---")

# Retrieve raw data from session state
if "raw_data" not in st.session_state:
    st.warning("Data not loaded. Please run the main app.")
    st.stop()

raw_data = st.session_state["raw_data"]

# Filter data
filtered_data = render_sidebar_filters(raw_data)
df_prices = filtered_data["prices"]

if df_prices.empty:
    st.info("No pricing records match the selected filter criteria. Try expanding your search filters.")
    st.stop()

# Export button for prices data
csv_data = df_prices.to_csv(index=False).encode('utf-8')
st.download_button(
    label="📥 Download Filtered Pricing Dataset (CSV)",
    data=csv_data,
    file_name="filtered_prices.csv",
    mime="text/csv",
    use_container_width=False
)
st.markdown(" ")

# Render Visualizations in structured grid
# Row 1: Line Chart (Full Width)
st.subheader("📈 Historical Price Trend Analysis")
with st.spinner("Plotting price trends..."):
    fig_trend = charts.plot_price_trend(df_prices)
    st.plotly_chart(fig_trend, use_container_width=True)
st.markdown("---")

# Row 2: Side-by-Side Charts
col1, col2 = st.columns(2)
with col1:
    st.subheader("📊 Average Price by Polymer Type")
    with st.spinner("Analyzing average prices..."):
        fig_avg = charts.plot_avg_price_by_material(df_prices)
        st.plotly_chart(fig_avg, use_container_width=True)

with col2:
    st.subheader("⚖️ Price Spreads: Highest vs Lowest")
    with st.spinner("Calculating high/low spreads..."):
        fig_spread = charts.plot_high_low_prices(df_prices)
        st.plotly_chart(fig_spread, use_container_width=True)
st.markdown("---")

# Row 3: Side-by-Side Charts
col3, col4 = st.columns(2)
with col3:
    st.subheader("🌐 Price Comparison across Regions")
    with st.spinner("Comparing regional prices..."):
        fig_reg = charts.plot_regional_price_comparison(df_prices)
        st.plotly_chart(fig_reg, use_container_width=True)

with col4:
    st.subheader("📅 Overall Market Price Movement")
    with st.spinner("Computing monthly pricing movement..."):
        fig_monthly = charts.plot_monthly_price_movement(df_prices)
        st.plotly_chart(fig_monthly, use_container_width=True)
st.markdown("---")

# Row 4: Distributions
col5, col6 = st.columns(2)
with col5:
    st.subheader("🎯 Price Density Distribution")
    with st.spinner("Plotting distribution histogram..."):
        fig_dist = charts.plot_price_distribution(df_prices)
        st.plotly_chart(fig_dist, use_container_width=True)

with col6:
    st.subheader("📦 Price Variance & Outliers (Box Plot)")
    with st.spinner("Plotting box plots..."):
        fig_box = charts.plot_price_boxplot(df_prices)
        st.plotly_chart(fig_box, use_container_width=True)
st.markdown("---")

# Row 5: Heatmap (Full Width)
st.subheader("🌡️ Average Price Matrix: Polymer vs Region")
with st.spinner("Generating pricing heatmap..."):
    fig_heatmap = charts.plot_material_region_heatmap(df_prices)
    st.plotly_chart(fig_heatmap, use_container_width=True)

st.markdown("---")

# Related Industry News section
st.subheader("📰 Related Polymer & Market News")
df_news = filtered_data.get("news", pd.DataFrame())
if not df_news.empty:
    # Limit to latest 5 news cards matching current price page filters
    latest_related = df_news.head(5)
    
    # Render news cards in a clean column or grid structure
    for idx, row in latest_related.iterrows():
        date_str = row["date"].strftime("%b %d, %Y")
        source = row["source"]
        title = row["title"]
        url = row["url"]
        content_str = str(row["content"])
        summary = content_str[:200] + ("..." if len(content_str) > 200 else "")
        snt = row["sentiment"]
        
        # Color codes matching sentiments
        if snt == "Positive":
            snt_color = "#00CC96"
        elif snt == "Negative":
            snt_color = "#EF553B"
        else:
            snt_color = "#888888"
            
        st.markdown(f"""<div style="background-color: var(--secondary-background-color); border: 1px solid rgba(128, 128, 128, 0.2); padding: 15px; border-radius: 8px; margin-bottom: 12px; border-left: 4px solid {snt_color};">
    <div style="font-weight: 600; font-size: 1.05rem;">{title}</div>
    <div style="font-size: 0.8rem; color: #888888; margin-top: 4px; margin-bottom: 8px;">
        <span style="background-color: rgba(99, 110, 250, 0.2); color: #636EFA; padding: 2px 6px; border-radius: 3px;">📰 {source}</span>
        <span style="margin-left: 8px;">📅 {date_str}</span>
        <span style="margin-left: 8px; font-weight: bold; color: {snt_color};">{snt}</span>
    </div>
    <div style="font-size: 0.9rem; line-height: 1.4;">{summary}</div>
    {f'<div style="margin-top: 8px;"><a href="{url}" target="_blank" style="color: #636EFA; font-size: 0.85rem; font-weight: 500; text-decoration: none;">Read Full Article ➔</a></div>' if url else ''}
</div>""", unsafe_allow_html=True)
else:
    st.info("No related industry news updates match the active pricing filters.")
