import streamlit as st
import pandas as pd
from utils.loader import get_latest_update_date
from utils.filters import render_sidebar_filters
from utils.insights import generate_dynamic_insights, compute_price_statistics, plot_correlation_heatmap

# Title
st.title("💼 Executive Market Intelligence Summary")
st.markdown("---")

# Retrieve loaded data from session state
if "raw_data" not in st.session_state:
    st.warning("Data not loaded. Please run the main app.")
    st.stop()

raw_data = st.session_state["raw_data"]

# Render filters in the sidebar and get filtered datasets
filtered_data = render_sidebar_filters(raw_data)

# Extract filtered datasets
df_prices = filtered_data["prices"]
df_competitors = filtered_data["competitors"]
df_customers = filtered_data["customers"]
df_materials = filtered_data["materials"]
df_manufacturers = filtered_data["manufacturers"]
df_market = filtered_data["market"]

# Get stats for KPIs
latest_update = get_latest_update_date()

# Count unique values
total_records = len(df_prices) + len(df_competitors) + len(df_customers) + len(df_materials)
num_materials = len(set(
    df_prices["Material"].dropna().unique().tolist() + 
    df_materials["Material"].dropna().unique().tolist()
))
num_manufacturers = len(df_materials["Manufacturer"].dropna().unique())
num_customers = len(df_customers["Company Name"].dropna().unique())
num_competitors = len(df_competitors["Company Name"].dropna().unique())
num_countries = len(set(
    df_prices["Country"].dropna().unique().tolist() +
    df_competitors["Country"].dropna().unique().tolist() +
    df_customers["Country"].dropna().unique().tolist()
))

# Pricing stats
if not df_prices.empty:
    avg_price = df_prices["Price"].mean()
    high_price = df_prices["Price"].max()
    low_price = df_prices["Price"].min()
else:
    avg_price, high_price, low_price = 0.0, 0.0, 0.0

# Render KPI Columns
kpi_col1, kpi_col2, kpi_col3, kpi_col4, kpi_col5 = st.columns(5)

with kpi_col1:
    st.metric("Total Data Records", f"{total_records:,}")
    st.metric("Unique Polymers", f"{num_materials}")

with kpi_col2:
    st.metric("Manufacturers", f"{num_manufacturers}")
    st.metric("Competitors", f"{num_competitors}")

with kpi_col3:
    st.metric("Customers (RFQs)", f"{num_customers}")
    st.metric("Active Countries", f"{num_countries}")

with kpi_col4:
    st.metric("Avg Price (USD/MT)", f"${avg_price:,.1f}")
    st.metric("Highest Price (USD/MT)", f"${high_price:,.1f}")

with kpi_col5:
    st.metric("Lowest Price (USD/MT)", f"${low_price:,.1f}")
    st.metric("Latest Update", latest_update.split(" ")[0])

st.markdown("---")

# Main Content Layout: Insights on Left, Stats/Correlation on Right
col_left, col_right = st.columns([1, 1])

with col_left:
    st.subheader("💡 Market Insights")
    insights_list = generate_dynamic_insights(filtered_data)
    for insight in insights_list:
        st.markdown(f"- {insight}")
        
    st.markdown("---")
    st.subheader("📊 Price Statistics")
    stats_df = compute_price_statistics(df_prices)
    if not stats_df.empty:
        st.table(stats_df)
    else:
        st.info("No prices data matching current filters to show statistics.")

with col_right:
    st.subheader("🔗 Market Indicator Correlations")
    corr_fig = plot_correlation_heatmap(df_market)
    st.plotly_chart(corr_fig, use_container_width=True)

st.markdown("---")

# Recent News Widget on the Executive Summary page
st.subheader("📰 Latest Industry News")
df_news = filtered_data.get("news", pd.DataFrame())
if not df_news.empty:
    latest_news = df_news.head(5)
    for idx, row in latest_news.iterrows():
        date_str = row["date"].strftime("%b %d, %Y")
        source = row["source"]
        title = row["title"]
        url = row["url"]
        
        # Display as a clean list item
        if url:
            st.markdown(f"- **{date_str}** | *{source}* - [{title}]({url})")
        else:
            st.markdown(f"- **{date_str}** | *{source}* - {title}")
else:
    st.info("No recent news updates match the active filters.")

st.markdown("---")

# Data Explorer Section
st.subheader("🔍 Data Explorer & Source Tracking")
st.markdown("Explore, sort, search, and verify the scraped plastic market data records below. Click the links under **source_url** to inspect the source website.")

# Radio select for tables
explore_table_name = st.radio(
    "Select Table to Explore:",
    options=["Prices Data", "Competitors Data", "Customers Data", "Materials Catalog"],
    horizontal=True
)

# Map radio to dataset
target_df = None
if explore_table_name == "Prices Data":
    target_df = filtered_data["raw_prices"].copy() # Use raw spot prices for direct browsing
elif explore_table_name == "Competitors Data":
    target_df = df_competitors.copy()
elif explore_table_name == "Customers Data":
    target_df = df_customers.copy()
elif explore_table_name == "Materials Catalog":
    target_df = df_materials.copy()

if target_df is not None and not target_df.empty:
    # Text Search bar
    search_query = st.text_input("🔍 Search table records...", "")
    if search_query:
        # Search across all columns by converting to string
        mask = target_df.astype(str).apply(lambda x: x.str.contains(search_query, case=False)).any(axis=1)
        target_df = target_df[mask]

    # Handle clickable URLs
    if "source_url" in target_df.columns:
        # Render URLs as clickable HTML links, but we have to display them using st.dataframe with link columns configuration
        # Streamlit's st.dataframe allows link configuration:
        # st.dataframe(..., column_config={"source_url": st.column_config.LinkColumn("Source URL")})
        # This is a very clean way to do it natively in Streamlit!
        column_config = {
            "source_url": st.column_config.LinkColumn(
                "Source Link",
                help="Click to open source page",
                validate="^http",
                max_chars=100,
                display_text="Verify Source 🔗"
            )
        }
    else:
        column_config = {}

    # Pagination configuration
    page_size = 15
    total_len = len(target_df)
    total_pages = max(1, (total_len + page_size - 1) // page_size)
    
    col_p1, col_p2 = st.columns([1, 4])
    with col_p1:
        page_num = st.number_input("Page", min_value=1, max_value=total_pages, step=1, value=1)
    with col_p2:
        st.markdown(f"<p style='margin-top: 30px;'>Showing {(page_num-1)*page_size + 1} to {min(total_len, page_num*page_size)} of {total_len} records</p>", unsafe_allow_html=True)
        
    start_idx = (page_num - 1) * page_size
    end_idx = min(total_len, page_num * page_size)
    
    paginated_df = target_df.iloc[start_idx:end_idx]
    
    # Display table
    st.dataframe(
        paginated_df,
        column_config=column_config,
        use_container_width=True,
        hide_index=True
    )
    
    # Export button
    csv_data = target_df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Export Filtered Table to CSV",
        data=csv_data,
        file_name=f"filtered_{explore_table_name.lower().replace(' ', '_')}.csv",
        mime="text/csv",
        use_container_width=False
    )
else:
    st.info("No matching records found for the current filter criteria.")
