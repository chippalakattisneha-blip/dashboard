# Streamlit Analytics Dashboard - Global Plastic Market Intelligence

A professional, modern business intelligence dashboard built with Streamlit and Plotly to analyze and visualize plastic raw materials market intelligence data.

## Features

- **Executive Summary**: Comprehensive KPI cards and top insights.
- **Prices Dashboard**: Outlier box plots, monthly trends, regional comparisons, and distribution analysis.
- **Competitors Dashboard**: Market share pie charts, geographic presence, and competitor material distribution.
- **Manufacturers Dashboard**: Production stats, countries, materials comparison, and sunburst category maps.
- **Customers Dashboard**: Customer growth line chart, industry market share, and regional demand heatmaps.
- **Materials Dashboard**: Availability treemaps, catalog distributions, and an interactive Sankey flow diagram (`Manufacturers -> Materials -> Customers`).
- **Market Dashboard**: Regional activity indicators and market trends.
- **Unified Sidebar Filters**: Instantly filter all visualizations by Material, Polymer Type, Manufacturer, Competitor, Industry, Country, Region, Date Range, and Price Range.
- **Statistical & Correlation Analysis**: Descriptive statistical summary and a numeric correlation heatmap.
- **Data Explorer**: Fully searchable, sortable table with clickable source URLs and an export-to-CSV button.

## Setup & Running

1. **Verify Dependencies**: Make sure you have python installed and packages installed:
   ```bash
   pip install -r requirements.txt
   ```
2. **Run Streamlit**: Run the following command from this directory:
   ```bash
   streamlit run app.py
   ```
3. **Automatic Updates**: The dashboard automatically monitors the CSV files in the parent `output/` directory. Whenever the scraper writes updated CSV files, the dashboard will refresh.
