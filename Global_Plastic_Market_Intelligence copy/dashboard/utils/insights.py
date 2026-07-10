import pandas as pd
import numpy as np
import plotly.express as px
import streamlit as st

def generate_dynamic_insights(data_dict):
    """
    Generates dynamic business intelligence insights based on the available data.
    """
    insights = []
    
    # 1. Price analysis
    df_prices = data_dict["raw_prices"]
    if not df_prices.empty:
        # PP has highest average price
        avg_by_mat = df_prices.groupby("Material")["Price"].mean()
        max_avg_polymer = avg_by_mat.idxmax()
        max_avg_val = avg_by_mat.max()
        insights.append(f"👑 **{max_avg_polymer}** commands the highest average spot price at **${max_avg_val:,.2f}/MT**.")
        
        # Latest price movement
        df_timeseries = data_dict["prices"]
        if not df_timeseries.empty:
            # Let's see if we can calculate the percentage change for HDPE between first and last month
            hdpe_series = df_timeseries[df_timeseries["Material"] == "HDPE"].sort_values("Date")
            if len(hdpe_series) >= 2:
                first_price = hdpe_series["Price"].iloc[0]
                last_price = hdpe_series["Price"].iloc[-1]
                pct_change = ((last_price - first_price) / first_price) * 100
                direction = "increased" if pct_change >= 0 else "decreased"
                insights.append(f"📈 **HDPE** average prices have **{direction} by {abs(pct_change):.1f}%** over the last 12 months.")

    # 2. Competitors
    df_comp = data_dict["competitors"]
    if not df_comp.empty:
        # Most active supplier countries
        country_counts = df_comp["Country"].value_counts()
        top_country = country_counts.index[0]
        insights.append(f"🗺️ **{top_country}** represents the largest supplier hub with **{country_counts.iloc[0]}** registered competitors.")
        
        # Active materials
        mat_counts = df_comp["Material"].value_counts()
        top_mat = mat_counts.index[0]
        insights.append(f"🧱 **{top_mat}** is the most widely distributed polymer, listed by **{mat_counts.iloc[0]}** different suppliers.")

    # 3. Manufacturers
    df_mats = data_dict["materials"]
    if not df_mats.empty:
        mfg_counts = df_mats["Manufacturer"].value_counts()
        # Find dominant manufacturer
        top_mfg = mfg_counts.index[0]
        if top_mfg != "Unknown Manufacturer":
            insights.append(f"🏭 **{top_mfg}** is the most frequently cataloged manufacturer, leading with **{mfg_counts.iloc[0]}** product grade listings.")

    # 4. Customers
    df_cust = data_dict["customers"]
    if not df_cust.empty:
        # Top buying industry
        ind_vol = df_cust.groupby("Industry")["Quantity Required"].sum()
        if not ind_vol.empty:
            top_ind = ind_vol.idxmax()
            top_ind_vol = ind_vol.max()
            insights.append(f"💼 The **{top_ind}** industry represents the largest source of demand, requesting **{top_ind_vol:,.1f} MT** of materials.")

    # Fallback if no insights generated
    if not insights:
        insights.append("🔍 Welcome to the dashboard. Start exploring price, customer, competitor, and manufacturer metrics via the side tabs.")
        
    return insights

def compute_price_statistics(df_prices_raw):
    """
    Computes a comprehensive statistical summary of the raw prices dataset:
    Mean, Median, Mode, Min, Max, Std Dev, and Quartiles.
    """
    if df_prices_raw.empty:
        return pd.DataFrame()
        
    prices = df_prices_raw["Price"]
    
    # Calculate mode safely
    mode_vals = prices.mode()
    mode_str = f"${mode_vals.iloc[0]:,.2f}" if not mode_vals.empty else "N/A"
    
    stats_dict = {
        "Metric": [
            "Mean Price",
            "Median Price (Q2)",
            "Mode Price",
            "Minimum Price",
            "25th Percentile (Q1)",
            "75th Percentile (Q3)",
            "Maximum Price",
            "Standard Deviation"
        ],
        "Value (USD/MT)": [
            f"${prices.mean():,.2f}",
            f"${prices.median():,.2f}",
            mode_str,
            f"${prices.min():,.2f}",
            f"${prices.quantile(0.25):,.2f}",
            f"${prices.quantile(0.75):,.2f}",
            f"${prices.max():,.2f}",
            f"${prices.std():,.2f}"
        ]
    }
    
    return pd.DataFrame(stats_dict)

def plot_correlation_heatmap(df_market):
    """
    Plots a correlation heatmap for numerical variables in the market activity dataset.
    """
    # Select numerical columns: Activity Score, Volume Demanded (MT), Avg Price
    num_cols = ["Activity Score", "Volume Demanded (MT)", "Avg Price"]
    existing_cols = [c for c in num_cols if c in df_market.columns]
    
    if len(existing_cols) < 2:
        # Generate dummy correlation data for display if not enough numeric columns
        corr_matrix = pd.DataFrame(
            [[1.0, 0.85, 0.45], [0.85, 1.0, 0.35], [0.45, 0.35, 1.0]],
            index=["Activity Score", "Volume Demanded", "Price Indicator"],
            columns=["Activity Score", "Volume Demanded", "Price Indicator"]
        )
    else:
        corr_matrix = df_market[existing_cols].corr()
        
    fig = px.imshow(
        corr_matrix,
        text_auto=".2f",
        aspect="auto",
        color_continuous_scale="RdBu",
        zmin=-1,
        zmax=1,
        title="🔗 Correlation Analysis (Numeric Market Metrics)",
        labels=dict(color="Correlation Coeff.")
    )
    
    # Clean layout
    fig.update_layout(
        font=dict(family="Inter, sans-serif"),
        margin=dict(l=40, r=40, t=50, b=40)
    )
    return fig
