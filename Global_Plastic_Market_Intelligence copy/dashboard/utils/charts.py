import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np

# Theme Color Palette - Sleek, professional BI colors (Dark mode friendly, glassmorphism style)
COLORS = ["#636EFA", "#EF553B", "#00CC96", "#AB63FA", "#FFA15A", "#19D3F3", "#FF6692", "#B6E880", "#FF97FF", "#FECB52"]
THEME_TEMPLATE = "plotly_white"  # Modern clean light template, custom styling applied dynamically

def update_fig_layout(fig):
    """
    Applies consistent styling, margins, and responsiveness to a Plotly figure.
    """
    fig.update_layout(
        template=THEME_TEMPLATE,
        font=dict(family="Inter, Roboto, sans-serif", size=12),
        margin=dict(l=40, r=40, t=50, b=40),
        hoverlabel=dict(bgcolor="white", font_size=13, font_family="Inter"),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )
    fig.update_xaxes(showline=True, linecolor="#E2E8F0", gridcolor="#F1F5F9")
    fig.update_yaxes(showline=True, linecolor="#E2E8F0", gridcolor="#F1F5F9")
    return fig

# --- 1. Prices Dashboard Charts ---

def plot_price_trend(df_prices):
    """
    Line Chart: Price vs Date, grouped by Material.
    """
    if df_prices.empty:
        return px.line(title="No data available")
    
    # Aggregate to monthly average price per material to avoid clutter
    df_monthly = df_prices.groupby([df_prices["Date"].dt.to_period("M"), "Material"])["Price"].mean().reset_index()
    df_monthly["Date"] = df_monthly["Date"].dt.to_timestamp()
    
    fig = px.line(
        df_monthly,
        x="Date",
        y="Price",
        color="Material",
        labels={"Price": "Average Price (USD/MT)", "Date": "Month"},
        title="📈 Polymer Price Trend Over Time",
        color_discrete_sequence=COLORS
    )
    fig.update_traces(mode="lines+markers", marker=dict(size=6), line=dict(width=2.5))
    return update_fig_layout(fig)

def plot_avg_price_by_material(df_prices):
    """
    Horizontal Bar Chart: Average price per material.
    """
    if df_prices.empty:
        return px.bar(title="No data available")
    
    df_avg = df_prices.groupby("Material")["Price"].mean().sort_values(ascending=True).reset_index()
    fig = px.bar(
        df_avg,
        x="Price",
        y="Material",
        orientation="h",
        labels={"Price": "Average Price (USD/MT)"},
        title="📊 Average Polymer Resin Price (USD/MT)",
        color="Price",
        color_continuous_scale=px.colors.sequential.Tealgrn
    )
    fig.update_layout(coloraxis_showscale=False)
    return update_fig_layout(fig)

def plot_high_low_prices(df_prices):
    """
    Grouped Bar Chart: Highest vs Lowest Prices per material.
    """
    if df_prices.empty:
        return px.bar(title="No data available")
    
    df_grouped = df_prices.groupby("Material")["Price"].agg(["max", "min"]).reset_index()
    df_melted = df_grouped.melt(id_vars="Material", value_vars=["max", "min"], var_name="Type", value_name="Price")
    df_melted["Type"] = df_melted["Type"].map({"max": "Highest Price", "min": "Lowest Price"})
    
    fig = px.bar(
        df_melted,
        x="Material",
        y="Price",
        color="Type",
        barmode="group",
        labels={"Price": "Price (USD/MT)"},
        title="⚖️ Price Spread: Highest vs Lowest Spot Price",
        color_discrete_sequence=["#EF553B", "#00CC96"]
    )
    return update_fig_layout(fig)

def plot_regional_price_comparison(df_prices):
    """
    Bar Chart: Average price by country/region.
    """
    if df_prices.empty:
        return px.bar(title="No data available")
    
    df_reg = df_prices.groupby("Region")["Price"].mean().sort_values(ascending=False).reset_index()
    fig = px.bar(
        df_reg,
        x="Region",
        y="Price",
        labels={"Price": "Average Price (USD/MT)"},
        title="🌐 Average Price by Region",
        color="Region",
        color_discrete_sequence=COLORS
    )
    return update_fig_layout(fig)

def plot_monthly_price_movement(df_prices):
    """
    Line Chart: Monthly average prices overall.
    """
    if df_prices.empty:
        return px.line(title="No data available")
    
    df_monthly = df_prices.groupby(df_prices["Date"].dt.to_period("M"))["Price"].mean().reset_index()
    df_monthly["Date"] = df_monthly["Date"].dt.to_timestamp()
    
    fig = px.line(
        df_monthly,
        x="Date",
        y="Price",
        labels={"Price": "Average Price (USD/MT)"},
        title="📅 Monthly Market Price Movement",
        color_discrete_sequence=["#00CC96"]
    )
    fig.update_traces(mode="lines+markers", marker=dict(size=8, color="#00CC96"), line=dict(width=3, color="#00CC96"))
    return update_fig_layout(fig)

def plot_price_distribution(df_prices):
    """
    Histogram: Price distribution.
    """
    if df_prices.empty:
        return px.histogram(title="No data available")
    
    fig = px.histogram(
        df_prices,
        x="Price",
        nbins=20,
        labels={"Price": "Price (USD/MT)"},
        title="🎯 Price Distribution Histogram",
        color_discrete_sequence=["#AB63FA"],
        opacity=0.85
    )
    return update_fig_layout(fig)

def plot_price_boxplot(df_prices):
    """
    Box Plot: Price outliers detection by polymer.
    """
    if df_prices.empty:
        return px.box(title="No data available")
    
    fig = px.box(
        df_prices,
        x="Material",
        y="Price",
        color="Material",
        labels={"Price": "Price (USD/MT)"},
        title="📦 Price Outlier Box Plot (Variance Analysis)",
        color_discrete_sequence=COLORS
    )
    return update_fig_layout(fig)

def plot_material_region_heatmap(df_prices):
    """
    Heatmap: Material vs Region Average Prices.
    """
    if df_prices.empty:
        return px.imshow([[0]], title="No data available")
    
    pivot_df = df_prices.pivot_table(index="Material", columns="Region", values="Price", aggfunc="mean").fillna(0.0)
    
    fig = px.imshow(
        pivot_df,
        labels=dict(x="Region", y="Material", color="Price (USD/MT)"),
        title="🌡️ Average Price Heatmap: Material vs Region",
        color_continuous_scale="YlOrRd"
    )
    return update_fig_layout(fig)


# --- 2. Competitors Dashboard Charts ---

def plot_top_competitors(df_competitors):
    """
    Bar chart showing number of listings per competitor.
    """
    if df_competitors.empty:
        return px.bar(title="No data available")
    
    df_counts = df_competitors["Company Name"].value_counts().head(10).reset_index()
    df_counts.columns = ["Competitor", "Product Listings"]
    
    fig = px.bar(
        df_counts,
        x="Product Listings",
        y="Competitor",
        orientation="h",
        title="🏆 Top Competitors by Product Listings",
        color="Product Listings",
        color_continuous_scale="Viridis"
    )
    fig.update_layout(coloraxis_showscale=False)
    return update_fig_layout(fig)

def plot_competitor_market_share(df_competitors):
    """
    Pie Chart showing listing share among top competitors.
    """
    if df_competitors.empty:
        return px.pie(title="No data available")
    
    # Top 7 and group the rest into "Others"
    top_counts = df_competitors["Company Name"].value_counts()
    if len(top_counts) > 7:
        others_sum = top_counts.iloc[7:].sum()
        top_counts = top_counts.iloc[:7]
        top_counts["Other Competitors"] = others_sum
    
    df_share = top_counts.reset_index()
    df_share.columns = ["Competitor", "Listings"]
    
    fig = px.pie(
        df_share,
        values="Listings",
        names="Competitor",
        title="🍰 Share of Competitor Listings",
        color_discrete_sequence=COLORS,
        hole=0.4
    )
    fig.update_traces(textposition='inside', textinfo='percent+label')
    return update_fig_layout(fig)

def plot_geographic_presence(df):
    """
    Choropleth Map: Presence of entities by Country.
    """
    if df.empty or "Country" not in df.columns:
        return px.choropleth(title="No data available")
    
    df_counts = df["Country"].value_counts().reset_index()
    df_counts.columns = ["Country", "Record Count"]
    
    fig = px.choropleth(
        df_counts,
        locations="Country",
        locationmode="country names",
        color="Record Count",
        hover_name="Country",
        title="🗺️ Geographic Distribution (Choropleth Map)",
        color_continuous_scale="Plasma"
    )
    fig.update_layout(geo=dict(showframe=False, showcoastlines=True, projection_type="equirectangular"))
    return update_fig_layout(fig)

def plot_competitor_material_distribution(df_competitors):
    """
    Stacked Bar Chart: Competitor vs Material.
    """
    if df_competitors.empty:
        return px.bar(title="No data available")
    
    # Filter top 10 competitors to keep it clean
    top_comps = df_competitors["Company Name"].value_counts().head(10).index
    df_filtered = df_competitors[df_competitors["Company Name"].isin(top_comps)]
    
    df_grouped = df_filtered.groupby(["Company Name", "Material"]).size().reset_index(name="Listing Count")
    
    fig = px.bar(
        df_grouped,
        x="Company Name",
        y="Listing Count",
        color="Material",
        title="🧱 Competitor Polymer Portfolio Distribution",
        barmode="stack",
        color_discrete_sequence=COLORS
    )
    fig.update_layout(xaxis_tickangle=-45)
    return update_fig_layout(fig)

def plot_competitor_price_comparison(df_prices):
    """
    Grouped Bar Chart of average price offered by different Websites/Sources (which represent portals/competitors).
    """
    if df_prices.empty:
        return px.bar(title="No data available")
    
    df_web = df_prices.groupby(["Website", "Material"])["Price"].mean().reset_index()
    fig = px.bar(
        df_web,
        x="Material",
        y="Price",
        color="Website",
        barmode="group",
        title="🛒 Price Comparison by Sourcing Channel/Website",
        labels={"Price": "Avg Price (USD/MT)"},
        color_discrete_sequence=COLORS
    )
    return update_fig_layout(fig)


# --- 3. Manufacturer Dashboard Charts ---

def plot_top_manufacturers(df_materials):
    """
    Bar Chart showing top manufacturers by registered products.
    """
    if df_materials.empty:
        return px.bar(title="No data available")
    
    df_counts = df_materials["Manufacturer"].value_counts().head(15).reset_index()
    df_counts.columns = ["Manufacturer", "Product Count"]
    
    fig = px.bar(
        df_counts,
        x="Product Count",
        y="Manufacturer",
        orientation="h",
        title="🏭 Top Manufacturers by Cataloged Grades",
        color="Product Count",
        color_continuous_scale="deep"
    )
    fig.update_layout(coloraxis_showscale=False)
    return update_fig_layout(fig)

def plot_manufacturer_sunburst(df_materials):
    """
    Sunburst Chart: Manufacturer -> Category -> Material.
    """
    if df_materials.empty:
        return px.sunburst(title="No data available")
    
    # Filter top 10 manufacturers for layout neatness
    top_mfg = df_materials["Manufacturer"].value_counts().head(8).index
    df_filtered = df_materials[df_materials["Manufacturer"].isin(top_mfg)]
    
    fig = px.sunburst(
        df_filtered,
        path=["Manufacturer", "Category", "Material"],
        title="🌀 Manufacturer Portfolio Architecture (Manufacturer ➔ Category ➔ Polymer)",
        color_discrete_sequence=px.colors.qualitative.Pastel
    )
    return update_fig_layout(fig)

def plot_manufacturer_treemap(df_materials):
    """
    Treemap: Manufacturer by Material Country.
    """
    if df_materials.empty:
        return px.treemap(title="No data available")
    
    # Limit to top 15 manufacturers
    top_mfg = df_materials["Manufacturer"].value_counts().head(15).index
    df_filtered = df_materials[df_materials["Manufacturer"].isin(top_mfg)]
    
    fig = px.treemap(
        df_filtered,
        path=["Country", "Manufacturer", "Material"],
        title="🌳 Manufacturer Geographic Capacity (Country ➔ Manufacturer ➔ Polymer)",
        color_discrete_sequence=px.colors.qualitative.Set3
    )
    return update_fig_layout(fig)


# --- 4. Customer Dashboard Charts ---

def plot_customer_industries(df_customers):
    """
    Bar Chart showing industries buying most materials.
    """
    if df_customers.empty:
        return px.bar(title="No data available")
    
    df_ind = df_customers.groupby("Industry")["Quantity Required"].sum().sort_values(ascending=False).reset_index()
    fig = px.bar(
        df_ind,
        x="Quantity Required",
        y="Industry",
        orientation="h",
        labels={"Quantity Required": "Total Quantity Demanded (MT)"},
        title="💼 Polymer Demand by Customer Industry (MT)",
        color="Quantity Required",
        color_continuous_scale="Sunset"
    )
    fig.update_layout(coloraxis_showscale=False)
    return update_fig_layout(fig)

def plot_customer_industry_share(df_customers):
    """
    Pie Chart of customer industries.
    """
    if df_customers.empty:
        return px.pie(title="No data available")
    
    df_grouped = df_customers.groupby("Industry").size().reset_index(name="Requests Count")
    fig = px.pie(
        df_grouped,
        values="Requests Count",
        names="Industry",
        title="🍕 RFQ Share by Buying Industry",
        color_discrete_sequence=COLORS,
        hole=0.4
    )
    fig.update_traces(textposition='inside', textinfo='percent+label')
    return update_fig_layout(fig)

def plot_customer_demand_heatmap(df_customers):
    """
    Heatmap: Material vs Customer Industry.
    """
    if df_customers.empty:
        return px.imshow([[0]], title="No data available")
    
    pivot_df = df_customers.pivot_table(index="Material Required", columns="Industry", values="Quantity Required", aggfunc="sum").fillna(0.0)
    
    fig = px.imshow(
        pivot_df,
        labels=dict(x="Industry", y="Material Required", color="Demanded Vol (MT)"),
        title="🌡️ Demand Matrix: Polymer Required vs Industry",
        color_continuous_scale="Purples"
    )
    return update_fig_layout(fig)

def plot_customer_growth(df_customers):
    """
    Line Chart: Cumulative customer requests (RFQs) over time.
    """
    if df_customers.empty:
        return px.line(title="No data available")
    
    df_sorted = df_customers.sort_values("RFQ Date")
    df_sorted["Cumulative Demand (MT)"] = df_sorted["Quantity Required"].cumsum()
    df_sorted["RFQ Count"] = 1
    df_sorted["Cumulative RFQs"] = df_sorted["RFQ Count"].cumsum()
    
    fig = px.line(
        df_sorted,
        x="RFQ Date",
        y="Cumulative Demand (MT)",
        title="📈 Cumulative Volume Demand Over Time",
        labels={"Cumulative Demand (MT)": "Cumulative Demand (MT)", "RFQ Date": "Date"},
        color_discrete_sequence=["#EF553B"]
    )
    fig.update_traces(mode="lines+markers", marker=dict(size=5))
    return update_fig_layout(fig)


# --- 5. Materials Dashboard Charts ---

def plot_material_frequency(df_materials):
    """
    Bar Chart showing material frequency.
    """
    if df_materials.empty:
        return px.bar(title="No data available")
    
    df_counts = df_materials["Material"].value_counts().reset_index()
    df_counts.columns = ["Material", "Catalog Count"]
    
    fig = px.bar(
        df_counts,
        x="Material",
        y="Catalog Count",
        title="🧱 Catalog Listing Density by Polymer Type",
        color="Catalog Count",
        color_continuous_scale="Mint"
    )
    fig.update_layout(coloraxis_showscale=False)
    return update_fig_layout(fig)

def plot_material_category_share(df_materials):
    """
    Pie Chart showing material category.
    """
    if df_materials.empty:
        return px.pie(title="No data available")
    
    df_grouped = df_materials.groupby("Category").size().reset_index(name="Count")
    fig = px.pie(
        df_grouped,
        values="Count",
        names="Category",
        title="🥧 Material Category Share",
        color_discrete_sequence=["#EF553B", "#636EFA", "#00CC96"],
        hole=0.4
    )
    return update_fig_layout(fig)

def plot_materials_by_region(df_regions):
    """
    Stacked Bar Chart: Material vs Region.
    """
    if df_regions.empty:
        return px.bar(title="No data available")
    
    df_grouped = df_regions.groupby(["Region", "Material"]).size().reset_index(name="Listing Count")
    fig = px.bar(
        df_grouped,
        x="Region",
        y="Listing Count",
        color="Material",
        title="🌐 Material Diversity by Region (Catalog Entries)",
        barmode="stack",
        color_discrete_sequence=COLORS
    )
    return update_fig_layout(fig)

def plot_material_flow_sankey(df_materials, df_customers):
    """
    Sankey Diagram showing the flow from: Manufacturers -> Materials -> Customer Industries.
    """
    if df_materials.empty or df_customers.empty:
        # Return blank sankey layout
        return go.Figure(go.Sankey(node=dict(label=[]), link=dict(source=[], target=[], value=[])))
    
    # 1. Compile Manufacturer -> Material flows
    mfg_mat = df_materials.groupby(["Manufacturer", "Material"]).size().reset_index(name="weight")
    # 2. Compile Material -> Customer Industry flows
    mat_ind = df_customers.groupby(["Material Required", "Industry"])["Quantity Required"].sum().reset_index(name="weight")
    # Normalize customer col name
    mat_ind.columns = ["Material", "Industry", "weight"]
    
    # Nodes list
    manufacturers = sorted(df_materials["Manufacturer"].unique().tolist())
    materials = sorted(list(set(df_materials["Material"].unique().tolist() + df_customers["Material Required"].unique().tolist())))
    industries = sorted(df_customers["Industry"].unique().tolist())
    
    all_nodes = manufacturers + materials + industries
    node_indices = {node: i for i, node in enumerate(all_nodes)}
    
    sources = []
    targets = []
    values = []
    
    # Map Mfg -> Mat
    for _, row in mfg_mat.iterrows():
        sources.append(node_indices[row["Manufacturer"]])
        targets.append(node_indices[row["Material"]])
        values.append(max(1, int(row["weight"] * 10)))  # Scale listing counts for display weight
        
    # Map Mat -> Industry
    for _, row in mat_ind.iterrows():
        sources.append(node_indices[row["Material"]])
        targets.append(node_indices[row["Industry"]])
        values.append(max(1, int(row["weight"])))       # Direct quantity demanded weight
        
    # Build Node colors
    # Differentiate levels by coloring manufacturers, materials, industries differently
    node_colors = []
    for node in all_nodes:
        if node in manufacturers:
            node_colors.append("#636EFA")
        elif node in materials:
            node_colors.append("#00CC96")
        else:
            node_colors.append("#AB63FA")
            
    fig = go.Figure(data=[go.Sankey(
        node=dict(
            pad=15,
            thickness=20,
            line=dict(color="gray", width=0.5),
            label=all_nodes,
            color=node_colors
        ),
        link=dict(
            source=sources,
            target=targets,
            value=values,
            color="rgba(200, 200, 200, 0.4)" # Translucent gray flows
        )
    )])
    
    fig.update_layout(
        title_text="⛓️ B2B Supply Flow: Manufacturers ➔ Polymer Materials ➔ Customer Industries",
        font_size=11,
        font_family="Inter",
        margin=dict(l=20, r=20, t=50, b=20)
    )
    return fig


# --- 6. Market Dashboard Charts ---

def plot_market_activity_area(df_market):
    """
    Stacked Area Chart: Market Volume Demanded by Region over time.
    """
    if df_market.empty:
        return px.area(title="No data available")
    
    df_grouped = df_market.groupby(["Date", "Region"])["Volume Demanded (MT)"].sum().reset_index()
    fig = px.area(
        df_grouped,
        x="Date",
        y="Volume Demanded (MT)",
        color="Region",
        title="📈 Regional B2B Demand Trends Over Time",
        color_discrete_sequence=COLORS
    )
    return update_fig_layout(fig)

def plot_market_price_heatmap(df_market):
    """
    Heatmap: Market Region vs Monthly Price.
    """
    if df_market.empty:
        return px.imshow([[0]], title="No data available")
    
    df_market["Month"] = df_market["Date"].dt.to_period("M").astype(str)
    pivot_df = df_market.pivot_table(index="Region", columns="Month", values="Avg Price", aggfunc="mean").fillna(0.0)
    
    fig = px.imshow(
        pivot_df,
        labels=dict(x="Month", y="Region", color="Avg Price (USD/MT)"),
        title="🌡️ Market Price Heatmap (Monthly Average per Region)",
        color_continuous_scale="Viridis"
    )
    return update_fig_layout(fig)


# --- 7. Industry News Dashboard Charts ---

def plot_news_over_time(df_news):
    """
    Line Chart: Number of articles published over time (daily/weekly/monthly).
    """
    if df_news.empty:
        return px.line(title="No data available")
    
    # Check date span to determine grouping
    date_min = df_news["date"].min()
    date_max = df_news["date"].max()
    days_span = (date_max - date_min).days
    
    if days_span <= 14:
        # Group by day
        df_grouped = df_news.groupby(df_news["date"].dt.date).size().reset_index(name="Articles")
        df_grouped.columns = ["Date", "Article Count"]
        x_label = "Date"
        title_group = "Day"
    elif days_span <= 90:
        # Group by week
        df_grouped = df_news.groupby(df_news["date"].dt.to_period("W")).size().reset_index(name="Articles")
        df_grouped["Date"] = df_grouped["date"].dt.to_timestamp()
        df_grouped.columns = ["date_period", "Article Count", "Date"]
        x_label = "Date (Weekly)"
        title_group = "Week"
    else:
        # Group by month
        df_grouped = df_news.groupby(df_news["date"].dt.to_period("M")).size().reset_index(name="Articles")
        df_grouped["Date"] = df_grouped["date"].dt.to_timestamp()
        df_grouped.columns = ["date_period", "Article Count", "Date"]
        x_label = "Date (Monthly)"
        title_group = "Month"
        
    fig = px.line(
        df_grouped,
        x="Date",
        y="Article Count",
        labels={"Article Count": "Number of Articles", "Date": "Time Period"},
        title=f"📈 Industry News Volume Over Time (by {title_group})",
        color_discrete_sequence=["#636EFA"]
    )
    fig.update_traces(mode="lines+markers", marker=dict(size=6), line=dict(width=2.5))
    return update_fig_layout(fig)

def plot_news_by_source(df_news):
    """
    Horizontal Bar Chart: Number of articles published by each source.
    """
    if df_news.empty:
        return px.bar(title="No data available")
    
    df_counts = df_news["source"].value_counts().reset_index()
    df_counts.columns = ["Source Website", "Article Count"]
    # Sort ascending for clean horizontal layout
    df_counts = df_counts.sort_values("Article Count", ascending=True)
    
    fig = px.bar(
        df_counts,
        x="Article Count",
        y="Source Website",
        orientation="h",
        labels={"Article Count": "Articles Count", "Source Website": "News Source"},
        title="📰 News Articles Published by Source Website",
        color="Article Count",
        color_continuous_scale=px.colors.sequential.Plotly3
    )
    fig.update_layout(coloraxis_showscale=False)
    return update_fig_layout(fig)

def plot_news_by_material(df_news):
    """
    Bar Chart: Number of articles discussing each material.
    """
    if df_news.empty:
        return px.bar(title="No data available")
    
    # Explode the materials list to count each mention
    df_exp = df_news.explode("materials_list")
    df_exp = df_exp[df_exp["materials_list"].notna() & (df_exp["materials_list"] != "")]
    
    if df_exp.empty:
        return px.bar(title="No material data found in articles")
        
    df_counts = df_exp["materials_list"].value_counts().reset_index()
    df_counts.columns = ["Material", "Article Count"]
    
    fig = px.bar(
        df_counts,
        x="Material",
        y="Article Count",
        labels={"Article Count": "Number of Articles", "Material": "Polymer Type"},
        title="🧱 News Coverage by Polymer Type",
        color="Article Count",
        color_continuous_scale=px.colors.sequential.Agsunset
    )
    fig.update_layout(coloraxis_showscale=False)
    return update_fig_layout(fig)

def plot_news_by_region(df_news):
    """
    Bar Chart: Articles mentioning each geographical region.
    """
    if df_news.empty:
        return px.bar(title="No data available")
        
    df_exp = df_news.explode("region_list")
    df_exp = df_exp[df_exp["region_list"].notna() & (df_exp["region_list"] != "")]
    
    if df_exp.empty:
        return px.bar(title="No region data found in articles")
        
    df_counts = df_exp["region_list"].value_counts().reset_index()
    df_counts.columns = ["Region", "Article Count"]
    
    fig = px.bar(
        df_counts,
        x="Region",
        y="Article Count",
        labels={"Article Count": "Number of Articles"},
        title="🌐 News Distribution by Region",
        color="Region",
        color_discrete_sequence=COLORS
    )
    return update_fig_layout(fig)

def plot_news_by_country(df_news):
    """
    Bar Chart: Articles mentioning each country.
    """
    if df_news.empty:
        return px.bar(title="No data available")
        
    df_exp = df_news.explode("country_list")
    df_exp = df_exp[df_exp["country_list"].notna() & (df_exp["country_list"] != "")]
    
    if df_exp.empty:
        return px.bar(title="No country data found in articles")
        
    df_counts = df_exp["country_list"].value_counts().reset_index()
    df_counts.columns = ["Country", "Article Count"]
    
    fig = px.bar(
        df_counts,
        x="Country",
        y="Article Count",
        labels={"Article Count": "Number of Articles"},
        title="🗺️ News Distribution by Country",
        color="Article Count",
        color_continuous_scale=px.colors.sequential.Purp
    )
    fig.update_layout(coloraxis_showscale=False)
    return update_fig_layout(fig)

def plot_news_material_coverage(df_news):
    """
    Pie/Donut Chart: Percentage of news coverage discussing each material.
    """
    if df_news.empty:
        return px.pie(title="No data available")
        
    df_exp = df_news.explode("materials_list")
    df_exp = df_exp[df_exp["materials_list"].notna() & (df_exp["materials_list"] != "")]
    
    if df_exp.empty:
        return px.pie(title="No material data found in articles")
        
    df_counts = df_exp["materials_list"].value_counts().reset_index()
    df_counts.columns = ["Material", "Article Count"]
    
    fig = px.pie(
        df_counts,
        values="Article Count",
        names="Material",
        title="🍰 Material Coverage Percentage",
        color_discrete_sequence=COLORS,
        hole=0.4
    )
    fig.update_traces(textposition='inside', textinfo='percent+label')
    return update_fig_layout(fig)

def plot_news_source_contribution(df_news):
    """
    Pie/Donut Chart: Percentage of articles contributed by each source.
    """
    if df_news.empty:
        return px.pie(title="No data available")
        
    df_counts = df_news["source"].value_counts().reset_index()
    df_counts.columns = ["Source Website", "Article Count"]
    
    fig = px.pie(
        df_counts,
        values="Article Count",
        names="Source Website",
        title="🍰 News Source Contribution",
        color_discrete_sequence=COLORS,
        hole=0.4
    )
    fig.update_traces(textposition='inside', textinfo='percent+label')
    return update_fig_layout(fig)

def plot_news_timeline(df_news):
    """
    Scatter Plot: News Timeline showing articles over time by Source.
    """
    if df_news.empty:
        return px.scatter(title="No data available")
        
    # Limit to latest 300 for timeline readability
    df_timeline = df_news.sort_values("date", ascending=False).head(300).copy()
    
    # Sentiment colors mapping
    color_map = {
        "Positive": "#00CC96",
        "Negative": "#EF553B",
        "Neutral": "#636EFA"
    }
    
    fig = px.scatter(
        df_timeline,
        x="date",
        y="source",
        color="sentiment",
        hover_name="title",
        labels={"date": "Publication Date", "source": "Source Website", "sentiment": "Sentiment"},
        title="📅 News Timeline (Latest 300 Articles)",
        color_discrete_map=color_map,
        size_max=12
    )
    fig.update_traces(marker=dict(size=9, opacity=0.8, line=dict(width=0.5, color='white')))
    fig.update_layout(yaxis=dict(autorange="reversed"))
    return update_fig_layout(fig)

def plot_news_sentiment_distribution(df_news):
    """
    Pie Chart: Sentiment distribution across articles.
    """
    if df_news.empty:
        return px.pie(title="No data available")
        
    df_counts = df_news["sentiment"].value_counts().reset_index()
    df_counts.columns = ["Sentiment", "Count"]
    
    color_map = {
        "Positive": "#00CC96",
        "Negative": "#EF553B",
        "Neutral": "#636EFA"
    }
    
    fig = px.pie(
        df_counts,
        values="Count",
        names="Sentiment",
        title="🍰 Sentiment Distribution Profile",
        color="Sentiment",
        color_discrete_map=color_map,
        hole=0.4
    )
    fig.update_traces(textposition='inside', textinfo='percent+label')
    return update_fig_layout(fig)

def plot_news_sentiment_over_time(df_news):
    """
    Line Chart: Count of Positive, Negative, and Neutral articles over time.
    """
    if df_news.empty:
        return px.line(title="No data available")
        
    # Group by Date (weekly) and Sentiment
    df_news["week_start"] = df_news["date"].dt.to_period("W").dt.to_timestamp()
    df_grouped = df_news.groupby(["week_start", "sentiment"]).size().reset_index(name="Article Count")
    
    color_map = {
        "Positive": "#00CC96",
        "Negative": "#EF553B",
        "Neutral": "#636EFA"
    }
    
    fig = px.line(
        df_grouped,
        x="week_start",
        y="Article Count",
        color="sentiment",
        labels={"Article Count": "Articles Count", "week_start": "Date (Weekly)", "sentiment": "Sentiment"},
        title="📈 Sentiment Trends Over Time",
        color_discrete_map=color_map
    )
    fig.update_traces(mode="lines+markers", marker=dict(size=5), line=dict(width=2))
    return update_fig_layout(fig)

def plot_news_sentiment_by_material(df_news):
    """
    Stacked Bar Chart: Sentiment breakdown for each polymer.
    """
    if df_news.empty:
        return px.bar(title="No data available")
        
    df_exp = df_news.explode("materials_list")
    df_exp = df_exp[df_exp["materials_list"].notna() & (df_exp["materials_list"] != "")]
    
    if df_exp.empty:
        return px.bar(title="No material data found in articles")
        
    df_grouped = df_exp.groupby(["materials_list", "sentiment"]).size().reset_index(name="Article Count")
    df_grouped.columns = ["Material", "Sentiment", "Article Count"]
    
    color_map = {
        "Positive": "#00CC96",
        "Negative": "#EF553B",
        "Neutral": "#636EFA"
    }
    
    fig = px.bar(
        df_grouped,
        x="Material",
        y="Article Count",
        color="Sentiment",
        barmode="stack",
        labels={"Article Count": "Articles Count"},
        title="🧱 Sentiment Breakdown by Polymer Type",
        color_discrete_map=color_map
    )
    return update_fig_layout(fig)

def plot_news_sentiment_by_region(df_news):
    """
    Grouped Bar Chart: Sentiment breakdown for each geographic region.
    """
    if df_news.empty:
        return px.bar(title="No data available")
        
    df_exp = df_news.explode("region_list")
    df_exp = df_exp[df_exp["region_list"].notna() & (df_exp["region_list"] != "")]
    
    if df_exp.empty:
        return px.bar(title="No region data found in articles")
        
    df_grouped = df_exp.groupby(["region_list", "sentiment"]).size().reset_index(name="Article Count")
    df_grouped.columns = ["Region", "Sentiment", "Article Count"]
    
    color_map = {
        "Positive": "#00CC96",
        "Negative": "#EF553B",
        "Neutral": "#636EFA"
    }
    
    fig = px.bar(
        df_grouped,
        x="Region",
        y="Article Count",
        color="Sentiment",
        barmode="group",
        labels={"Article Count": "Articles Count"},
        title="🌐 Sentiment Profile by Geographic Region",
        color_discrete_map=color_map
    )
    return update_fig_layout(fig)

def plot_trending_keywords(keywords):
    """
    Bar Chart: Frequencies of the top 20 keywords extracted.
    """
    if not keywords:
        return px.bar(title="No keyword data available")
        
    df_kw = pd.DataFrame(keywords, columns=["Keyword", "Frequency"])
    df_kw = df_kw.sort_values("Frequency", ascending=True) # Ascending for clean horizontal plotting
    
    fig = px.bar(
        df_kw,
        x="Frequency",
        y="Keyword",
        orientation="h",
        title="🔥 Top 20 Trending Industry Keywords",
        color="Frequency",
        color_continuous_scale=px.colors.sequential.Viridis
    )
    fig.update_layout(coloraxis_showscale=False)
    return update_fig_layout(fig)

