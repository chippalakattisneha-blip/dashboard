import streamlit as st
from utils.loader import load_all_data, get_file_mtimes

# 1. Page Configuration (must be called first)
st.set_page_config(
    page_title="Global Plastic Market Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Style CSS for high-fidelity styling
st.markdown("""
<style>
    /* Card aesthetics */
    .metric-card {
        background-color: #f8fafc;
        border: 1px solid #e2e8f0;
        padding: 20px;
        border-radius: 12px;
        box-shadow: 0 4px 6px -1px rgb(0 0 0 / 0.05);
        transition: transform 0.2s;
    }
    .metric-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 15px -3px rgb(0 0 0 / 0.1);
    }
    /* Link highlights */
    a {
        color: #636EFA !important;
        font-weight: 500;
        text-decoration: none;
    }
    a:hover {
        text-decoration: underline;
    }
</style>
""", unsafe_allow_html=True)

# 2. Cache invalidation check and load data
mtimes_hash = get_file_mtimes()
data_dict = load_all_data(mtimes_hash)

# Store loaded raw data in session state for pages to access
st.session_state["raw_data"] = data_dict

# 3. Setup Navigation routing matching the requested pages structure
pages = {
    "Dashboard Home": [
        st.Page("pages/Executive.py", title="Executive Summary", icon="💼", default=True),
        st.Page("pages/News.py", title="Industry News", icon="📰"),
    ],
    "Deep-Dive Analytics": [
        st.Page("pages/Prices.py", title="Prices Analysis", icon="💰"),
        st.Page("pages/Competitors.py", title="Competitor intelligence", icon="⚔️"),
        st.Page("pages/Manufacturers.py", title="Manufacturer Portfolio", icon="🏭"),
        st.Page("pages/Customers.py", title="Customer RFQ & Demand", icon="👥"),
        st.Page("pages/Materials.py", title="Materials Catalog", icon="🧱"),
        st.Page("pages/Market.py", title="Market Growth & Activity", icon="🌐"),
    ]
}

# Run navigation routing
pg = st.navigation(pages)
pg.run()
