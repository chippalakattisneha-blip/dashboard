import streamlit as st
import pandas as pd

def render_sidebar_filters(data_dict):
    """
    Renders sidebar filters dynamically based on datasets and filters all tables.
    Returns a dictionary of filtered dataframes.
    """
    st.sidebar.header("🔍 Global Dashboard Filters")
    st.sidebar.markdown("---")

    # Extract all possible unique filter values from relevant tables
    # Materials / Polymer Types
    all_materials = sorted(list(set(
        data_dict["prices"]["Material"].dropna().unique().tolist() +
        data_dict["competitors"]["Material"].dropna().unique().tolist() +
        data_dict["customers"]["Material Required"].dropna().unique().tolist() +
        data_dict["materials"]["Material"].dropna().unique().tolist()
    )))
    
    # Manufacturers
    all_mfgs = sorted(list(set(
        data_dict["prices"]["Manufacturer"].dropna().unique().tolist() +
        data_dict["materials"]["Manufacturer"].dropna().unique().tolist() +
        data_dict["manufacturers"]["Manufacturer"].dropna().unique().tolist()
    )))
    
    # Competitors
    all_comps = sorted(list(data_dict["competitors"]["Company Name"].dropna().unique()))
    
    # Customer Industries
    all_industries = sorted(list(data_dict["customers"]["Industry"].dropna().unique()))
    
    # Countries
    all_countries = sorted(list(set(
        data_dict["prices"]["Country"].dropna().unique().tolist() +
        data_dict["competitors"]["Country"].dropna().unique().tolist() +
        data_dict["customers"]["Country"].dropna().unique().tolist() +
        data_dict["materials"]["Country"].dropna().unique().tolist() +
        data_dict["manufacturers"]["Country"].dropna().unique().tolist()
    )))
    
    # Regions
    all_regions = sorted(list(set(
        data_dict["prices"]["Region"].dropna().unique().tolist() +
        data_dict["competitors"]["Region"].dropna().unique().tolist() +
        data_dict["customers"]["Region"].dropna().unique().tolist() +
        data_dict["manufacturers"]["Region"].dropna().unique().tolist() +
        data_dict["market"]["Region"].dropna().unique().tolist()
    )))

    # --- 1. Material Filter ---
    selected_materials = st.sidebar.multiselect(
        "Polymers (Materials)",
        options=all_materials,
        default=[],
        help="Select polymer types to filter. Leave empty for all."
    )

    # --- 2. Manufacturer Filter ---
    selected_mfgs = st.sidebar.multiselect(
        "Manufacturers",
        options=all_mfgs,
        default=[],
        help="Select manufacturers. Leave empty for all."
    )

    # --- 3. Competitor Filter ---
    selected_comps = st.sidebar.multiselect(
        "Competitors",
        options=all_comps,
        default=[],
        help="Select competitors. Leave empty for all."
    )

    # --- 4. Customer Industry Filter ---
    selected_industries = st.sidebar.multiselect(
        "Customer Industries",
        options=all_industries,
        default=[],
        help="Select buyer industries. Leave empty for all."
    )

    # --- 5. Region Filter ---
    selected_regions = st.sidebar.multiselect(
        "Regions",
        options=all_regions,
        default=[],
        help="Select geographic regions. Leave empty for all."
    )

    # --- 6. Country Filter ---
    selected_countries = st.sidebar.multiselect(
        "Countries",
        options=all_countries,
        default=[],
        help="Select countries. Leave empty for all."
    )

    # --- 7. Date Range Filter ---
    st.sidebar.subheader("📅 Date Filters")
    min_date = data_dict["prices"]["Date"].min()
    max_date = data_dict["prices"]["Date"].max()
    
    selected_date_range = st.sidebar.date_input(
        "Date Range",
        value=(min_date.date(), max_date.date()),
        min_value=min_date.date(),
        max_value=max_date.date(),
        help="Filter data by date range"
    )

    # --- 8. Price Range Filter ---
    st.sidebar.subheader("💰 Price Filter (USD/MT)")
    prices_usd = data_dict["prices"][data_dict["prices"]["Currency"] == "USD"]["Price"]
    if not prices_usd.empty:
        min_p = float(prices_usd.min())
        max_p = float(prices_usd.max())
    else:
        min_p, max_p = 50.0, 3000.0

    selected_price_range = st.sidebar.slider(
        "Price Range",
        min_value=max(0.0, min_p - 100.0),
        max_value=max_p + 100.0,
        value=(min_p, max_p),
        step=50.0
    )

    # Reset button
    if st.sidebar.button("Reset All Filters", use_container_width=True):
        st.rerun()

    # --- Apply Filtering ---
    filtered = {}

    for key, df in data_dict.items():
        if df.empty:
            filtered[key] = df.copy()
            continue
            
        f_df = df.copy()
        
        # Special filtering for news dataframe
        if key == "news":
            if selected_materials:
                f_df = f_df[f_df.apply(lambda r: r["material"] in selected_materials or any(m in selected_materials for m in r["materials_list"]), axis=1)]
            if selected_regions:
                f_df = f_df[f_df.apply(lambda r: r["region"] in selected_regions or any(reg in selected_regions for reg in r["region_list"]), axis=1)]
            if selected_countries:
                f_df = f_df[f_df.apply(lambda r: r["country"] in selected_countries or any(c in selected_countries for c in r["country_list"]), axis=1)]
            if len(selected_date_range) == 2:
                start_date, end_date = pd.to_datetime(selected_date_range[0]), pd.to_datetime(selected_date_range[1])
                f_df = f_df[(f_df["date"] >= start_date) & (f_df["date"] <= end_date)]
            if selected_mfgs:
                f_df = f_df[f_df.apply(lambda r: any(mfg.lower() in r["title"].lower() or mfg.lower() in r["content"].lower() for mfg in selected_mfgs), axis=1)]
            if selected_comps:
                f_df = f_df[f_df.apply(lambda r: any(comp.lower() in r["title"].lower() or comp.lower() in r["content"].lower() for comp in selected_comps), axis=1)]
            filtered[key] = f_df
            continue
        
        # Filter by Material
        if selected_materials:
            if "Material" in f_df.columns:
                f_df = f_df[f_df["Material"].isin(selected_materials)]
            elif "Material Required" in f_df.columns:
                f_df = f_df[f_df["Material Required"].isin(selected_materials)]
        
        # Filter by Manufacturer
        if selected_mfgs:
            if "Manufacturer" in f_df.columns:
                f_df = f_df[f_df["Manufacturer"].isin(selected_mfgs)]
        
        # Filter by Competitor
        if selected_comps:
            if key == "competitors":
                f_df = f_df[f_df["Company Name"].isin(selected_comps)]
            elif "Company Name" in f_df.columns and "Industry" not in f_df.columns:  # competitor in listings
                f_df = f_df[f_df["Company Name"].isin(selected_comps)]
        
        # Filter by Customer Industry
        if selected_industries:
            if "Industry" in f_df.columns:
                f_df = f_df[f_df["Industry"].isin(selected_industries)]
        
        # Filter by Region
        if selected_regions:
            if "Region" in f_df.columns:
                f_df = f_df[f_df["Region"].isin(selected_regions)]
        
        # Filter by Country
        if selected_countries:
            if "Country" in f_df.columns:
                f_df = f_df[f_df["Country"].isin(selected_countries)]

        # Filter by Date
        if len(selected_date_range) == 2:
            start_date, end_date = pd.to_datetime(selected_date_range[0]), pd.to_datetime(selected_date_range[1])
            for col in ["Date", "RFQ Date", "Date Added", "Date Cataloged"]:
                if col in f_df.columns:
                    f_df = f_df[(f_df[col] >= start_date) & (f_df[col] <= end_date)]

        # Filter by Price Range (Applies to prices / market / manufacturers where prices exist)
        min_pr, max_pr = selected_price_range
        # For prices table, filter rows where Price (in USD equivalent or currency) is in range
        # Note: We can filter row-by-row on USD price or just on Price column
        if key == "prices" or key == "raw_prices":
            if "Price" in f_df.columns:
                f_df = f_df[(f_df["Price"] >= min_pr) & (f_df["Price"] <= max_pr)]
        elif "Average Price" in f_df.columns:
            f_df = f_df[(f_df["Average Price"] >= min_pr) & (f_df["Average Price"] <= max_pr)]
        elif "Avg Price" in f_df.columns:
            f_df = f_df[(f_df["Avg Price"] >= min_pr) & (f_df["Avg Price"] <= max_pr)]

        filtered[key] = f_df

    return filtered
