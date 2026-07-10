import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from utils.filters import render_sidebar_filters
from utils import charts
from utils.news_analyzer import extract_trending_keywords

st.title("📰 Industry News Hub & Analytics")
st.markdown("Explore and correlate scraped plastic industry news articles from multiple websites to monitor trends, competitor intelligence, and market sentiment.")
st.markdown("---")

# Retrieve loaded raw data from session state
if "raw_data" not in st.session_state:
    st.warning("Data not loaded. Please run the main app.")
    st.stop()

raw_data = st.session_state["raw_data"]

# Render filters in the sidebar and get filtered datasets
filtered_data = render_sidebar_filters(raw_data)
df_news = filtered_data["news"]

# Local News overrides at top of page
col_sf1, col_sf2 = st.columns([2, 1])
with col_sf1:
    search_query = st.text_input("🔍 Search news articles (Title, Summary, or Content)...", "")
with col_sf2:
    selected_sentiments = st.multiselect(
        "Filter by Sentiment:",
        options=["Positive", "Neutral", "Negative"],
        default=[]
    )

# Apply local news filters
if search_query:
    mask = df_news.apply(lambda r: (
        search_query.lower() in str(r["title"]).lower() or 
        search_query.lower() in str(r["content"]).lower()
    ), axis=1)
    df_news = df_news[mask]

if selected_sentiments:
    df_news = df_news[df_news["sentiment"].isin(selected_sentiments)]

if df_news.empty:
    st.info("No industry news articles match the current filter criteria. Try clearing some filters in the sidebar or search bar.")
    st.stop()

# --- 1. News Statistics (KPIs) ---
st.subheader("📊 News Performance Indicators")

# Calculate time metrics based on current local date (2026-07-09)
now_date = datetime(2026, 7, 9)
articles_today = len(df_news[df_news["date"].dt.date == now_date.date()])
articles_week = len(df_news[df_news["date"] >= (now_date - timedelta(days=7))])
num_sources = df_news["source"].nunique()

# Count countries mentioned
all_countries = df_news.explode("country_list")["country_list"].dropna()
num_countries = all_countries.nunique()

# Most mentioned material
all_materials = df_news.explode("materials_list")["materials_list"].dropna()
most_mentioned_material = all_materials.value_counts().index[0] if not all_materials.empty else "None"

# Most active source
most_active_source = df_news["source"].value_counts().index[0] if not df_news.empty else "None"

kpi_col1, kpi_col2, kpi_col3, kpi_col4 = st.columns(4)
with kpi_col1:
    st.metric("Total Articles", f"{len(df_news):,}")
    st.metric("Articles Today", f"{articles_today}")
with kpi_col2:
    st.metric("Articles This Week", f"{articles_week}")
    st.metric("News Sources", f"{num_sources}")
with kpi_col3:
    st.metric("Countries Mentioned", f"{num_countries}")
    st.metric("Most Active Source", most_active_source)
with kpi_col4:
    st.metric("Top Polymer Mentioned", most_mentioned_material)

st.markdown("---")

# --- 2. AI Industry Insights ---
with st.expander("💡 AI Market Insights & Emerging Trends Panel", expanded=True):
    # Dynamic calculations for insights
    # discussed polymer this week
    df_week = df_news[df_news["date"] >= (now_date - timedelta(days=7))]
    week_mats = df_week.explode("materials_list")["materials_list"].dropna()
    top_week_mat = week_mats.value_counts().index[0] if not week_mats.empty else "N/A"
    
    # Fastest growing keyword (compare this week to last week)
    df_last_week = df_news[(df_news["date"] >= (now_date - timedelta(days=14))) & (df_news["date"] < (now_date - timedelta(days=7)))]
    
    kw_this_week = extract_trending_keywords(df_week, num_keywords=10)
    kw_last_week = extract_trending_keywords(df_last_week, num_keywords=10)
    
    kw_this_dict = dict(kw_this_week)
    kw_last_dict = dict(kw_last_week)
    
    fastest_growing = "Recycled Plastics"
    max_growth = -1.0
    for kw, count in kw_this_dict.items():
        prev_count = kw_last_dict.get(kw, 0)
        growth = (count - prev_count) / max(1, prev_count)
        if growth > max_growth and count > 2:
            max_growth = growth
            fastest_growing = kw.capitalize()
            
    # Regions
    regions_counts = df_news.explode("region_list")["region_list"].value_counts()
    top_region = regions_counts.index[0] if not regions_counts.empty else "Global"
    
    st.markdown(f"""<div style="background-color: var(--secondary-background-color); padding: 15px; border-radius: 8px; border-left: 5px solid #636EFA;">
<h4 style="margin-top:0;">🤖 Dynamic News Insights</h4>
<ul style="margin-bottom:0;">
    <li>🔥 <b>Most discussed polymer this week:</b> <span style="color:#636EFA; font-weight:bold;">{top_week_mat}</span> is dominating industry media coverage, driven by recycling validation efforts and brand claims.</li>
    <li>📈 <b>Fastest growing topic:</b> Discussions around <b>"{fastest_growing}"</b> have increased by <b>{max(0.0, max_growth)*100:.1f}%</b> compared to last week.</li>
    <li>📰 <b>Dominant Publisher:</b> <b>{most_active_source}</b> published the highest number of news updates (<b>{df_news['source'].value_counts().iloc[0] if not df_news.empty else 0} articles</b>), establishing itself as the primary channel.</li>
    <li>🌐 <b>Geographic Focus:</b> <b>{top_region}</b> region is receiving the highest share of industry coverage, focusing on capacity expansions and supply agreements.</li>
    <li>🌱 <b>Emerging Trend:</b> Regulatory guidelines in the EU (End-of-Life Vehicles) and PMDP increases in California are shifting corporate focus toward food-grade recycled PP and PET washer line installations.</li>
</ul>
</div>""", unsafe_allow_html=True)

st.markdown(" ")

# --- 3. Interactive Charts Tabs ---
st.subheader("📈 Industry News Visualization & Sentiment")
chart_tab1, chart_tab2, chart_tab3 = st.tabs([
    "📊 Volume & Coverage Trends",
    "🧱 Polymer & Geographic Share",
    "🌡️ Sentiment Profiles"
])

with chart_tab1:
    col_c1, col_c2 = st.columns(2)
    with col_c1:
        st.plotly_chart(charts.plot_news_over_time(df_news), use_container_width=True)
    with col_c2:
        st.plotly_chart(charts.plot_news_by_source(df_news), use_container_width=True)
        
    st.plotly_chart(charts.plot_news_timeline(df_news), use_container_width=True)
    st.plotly_chart(charts.plot_news_source_contribution(df_news), use_container_width=True)

with chart_tab2:
    col_c3, col_c4 = st.columns(2)
    with col_c3:
        st.plotly_chart(charts.plot_news_by_material(df_news), use_container_width=True)
        st.plotly_chart(charts.plot_news_material_coverage(df_news), use_container_width=True)
    with col_c4:
        st.plotly_chart(charts.plot_news_by_region(df_news), use_container_width=True)
        st.plotly_chart(charts.plot_news_by_country(df_news), use_container_width=True)

with chart_tab3:
    col_c5, col_c6 = st.columns(2)
    with col_c5:
        st.plotly_chart(charts.plot_news_sentiment_distribution(df_news), use_container_width=True)
        st.plotly_chart(charts.plot_news_sentiment_by_material(df_news), use_container_width=True)
    with col_c6:
        st.plotly_chart(charts.plot_news_sentiment_over_time(df_news), use_container_width=True)
        st.plotly_chart(charts.plot_news_sentiment_by_region(df_news), use_container_width=True)

st.markdown("---")

# --- 4. Trending Topics & Entities ---
st.subheader("🔥 Emerging Topics & Entity Extraction")
col_e1, col_e2 = st.columns(2)

with col_e1:
    st.write("### 🔤 Trending Keywords")
    keywords = extract_trending_keywords(df_news, num_keywords=20)
    if keywords:
        st.plotly_chart(charts.plot_trending_keywords(keywords), use_container_width=True)
        # Show table
        df_kw = pd.DataFrame(keywords, columns=["Keyword", "Frequency"])
        st.dataframe(df_kw, use_container_width=True, hide_index=True)
    else:
        st.info("No keywords extracted.")

with col_e2:
    st.write("### 🏢 Top Extracted Entities")
    # Explode entities
    df_exp_comps = df_news.explode("companies_list")["companies_list"].dropna()
    df_exp_comps = df_exp_comps[df_exp_comps != ""]
    top_comps = df_exp_comps.value_counts().head(10).reset_index()
    top_comps.columns = ["Company / Organization", "Mentions"]
    
    df_exp_countries = df_news.explode("country_list")["country_list"].dropna()
    top_countries = df_exp_countries.value_counts().head(10).reset_index()
    top_countries.columns = ["Country", "Mentions"]
    
    df_exp_mats = df_news.explode("materials_list")["materials_list"].dropna()
    top_mats = df_exp_mats.value_counts().head(10).reset_index()
    top_mats.columns = ["Material", "Mentions"]
    
    ent_tab1, ent_tab2, ent_tab3 = st.tabs(["🏢 Companies", "🗺️ Countries", "🧱 Materials"])
    with ent_tab1:
        if not top_comps.empty:
            st.dataframe(top_comps, use_container_width=True, hide_index=True)
        else:
            st.info("No companies extracted.")
    with ent_tab2:
        if not top_countries.empty:
            st.dataframe(top_countries, use_container_width=True, hide_index=True)
        else:
            st.info("No countries extracted.")
    with ent_tab3:
        if not top_mats.empty:
            st.dataframe(top_mats, use_container_width=True, hide_index=True)
        else:
            st.info("No materials extracted.")

st.markdown("---")

# --- 5. News Card Feed (Clean BI Layout) ---
st.subheader("📰 Latest News Feed")

# Pagination for the cards
cards_per_page = 5
total_cards = len(df_news)
total_news_pages = max(1, (total_cards + cards_per_page - 1) // cards_per_page)

col_np1, col_np2 = st.columns([1, 4])
with col_np1:
    news_page_num = st.number_input("Feed Page", min_value=1, max_value=total_news_pages, step=1, value=1)
with col_np2:
    st.markdown(f"<p style='margin-top: 30px;'>Showing {(news_page_num-1)*cards_per_page + 1} to {min(total_cards, news_page_num*cards_per_page)} of {total_cards} articles</p>", unsafe_allow_html=True)

start_card_idx = (news_page_num - 1) * cards_per_page
end_card_idx = min(total_cards, news_page_num * cards_per_page)

df_news_page = df_news.iloc[start_card_idx:end_card_idx]

# Injected Card Styling
st.markdown("""
<style>
    .news-card {
        background-color: var(--secondary-background-color);
        color: var(--text-color);
        border: 1px solid rgba(128, 128, 128, 0.2);
        padding: 20px;
        border-radius: 12px;
        margin-bottom: 20px;
        transition: transform 0.2s, box-shadow 0.2s;
    }
    .news-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 16px rgba(0,0,0,0.1);
        border-color: #636EFA;
    }
    .news-title {
        font-size: 1.2rem;
        font-weight: 600;
        margin-bottom: 8px;
        color: var(--text-color);
    }
    .news-meta {
        font-size: 0.85rem;
        color: #888888;
        margin-bottom: 12px;
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
    }
    .badge {
        padding: 3px 8px;
        border-radius: 4px;
        font-size: 0.75rem;
        font-weight: 500;
    }
    .badge-source { background-color: rgba(99, 110, 250, 0.2); color: #636EFA; }
    .badge-date { background-color: rgba(128, 128, 128, 0.15); color: #888888; }
    .badge-pos { background-color: rgba(0, 204, 150, 0.2); color: #00CC96; }
    .badge-neg { background-color: rgba(239, 85, 59, 0.2); color: #EF553B; }
    .badge-neu { background-color: rgba(128, 128, 128, 0.2); color: #888888; }
    .badge-mat { background-color: rgba(255, 161, 90, 0.2); color: #FFA15A; }
    .badge-reg { background-color: rgba(171, 99, 250, 0.2); color: #AB63FA; }
    .news-summary {
        font-size: 0.95rem;
        line-height: 1.5;
        margin-bottom: 12px;
    }
</style>
""", unsafe_allow_html=True)

for idx, row in df_news_page.iterrows():
    # Format date
    date_str = row["date"].strftime("%B %d, %Y")
    
    # Sentiment Badge
    snt = row["sentiment"]
    if snt == "Positive":
        snt_badge = f'<span class="badge badge-pos">🟢 Positive Sentiment</span>'
    elif snt == "Negative":
        snt_badge = f'<span class="badge badge-neg">🔴 Negative Sentiment</span>'
    else:
        snt_badge = f'<span class="badge badge-neu">⚪ Neutral Sentiment</span>'
        
    # Materials Badges
    mat_badges = "".join([f'<span class="badge badge-mat">🧱 {m}</span>' for m in row["materials_list"]])
    # Regions/Countries Badges
    loc_badges = "".join([f'<span class="badge badge-reg">🌐 {c}</span>' for c in row["country_list"]])
    
    # Summary
    content_str = str(row["content"])
    summary = content_str[:200] + ("..." if len(content_str) > 200 else "")
    
    # URL button
    url_btn = ""
    if row["url"]:
        url_btn = f"""<div style="margin-top: 10px;">
<a href="{row['url']}" target="_blank" style="
    display: inline-block;
    background-color: #636EFA;
    color: white !important;
    padding: 6px 14px;
    border-radius: 6px;
    font-size: 0.85rem;
    font-weight: 500;
    text-decoration: none;
">Read Full Article ➔</a>
</div>"""
        
    st.markdown(f"""<div class="news-card">
<div class="news-title">{row['title']}</div>
<div class="news-meta">
    <span class="badge badge-source">📰 {row['source']}</span>
    <span class="badge badge-date">📅 {date_str}</span>
    {snt_badge}
    {mat_badges}
    {loc_badges}
</div>
<div class="news-summary">{summary}</div>
{url_btn}
</div>""", unsafe_allow_html=True)

st.markdown("---")

# --- 6. News Explorer Table & Export ---
st.subheader("🔍 News Explorer & Export")
st.markdown("Search, sort, filter, and export the comprehensive scraped news data repository to a CSV file.")

# Prepare explorer dataframe
df_explorer = df_news.copy()
df_explorer["date"] = df_explorer["date"].dt.strftime("%Y-%m-%d")
df_explorer["materials_mentioned"] = df_explorer["materials_list"].apply(lambda l: ", ".join(l))
df_explorer["countries_mentioned"] = df_explorer["country_list"].apply(lambda l: ", ".join(l))
df_explorer["regions_mentioned"] = df_explorer["region_list"].apply(lambda l: ", ".join(l))

df_display = df_explorer[[
    "date", "title", "source", "materials_mentioned", 
    "regions_mentioned", "countries_mentioned", "sentiment", "url"
]]
df_display.columns = [
    "Date", "Title", "Source", "Materials", 
    "Region", "Country", "Sentiment", "Source URL"
]

# Text Search bar for table
search_table = st.text_input("🔍 Search table rows...", "")
if search_table:
    mask_table = df_display.astype(str).apply(lambda x: x.str.contains(search_table, case=False)).any(axis=1)
    df_display = df_display[mask_table]

column_config = {
    "Source URL": st.column_config.LinkColumn(
        "Source Link",
        help="Click to open source page",
        validate="^http",
        max_chars=100,
        display_text="Read Article 🔗"
    )
}

# Display Table
st.dataframe(
    df_display,
    column_config=column_config,
    use_container_width=True,
    hide_index=True
)

# Export button
csv_news = df_display.to_csv(index=False).encode('utf-8')
st.download_button(
    label="📥 Export Filtered News to CSV",
    data=csv_news,
    file_name="filtered_industry_news.csv",
    mime="text/csv",
    use_container_width=False
)
