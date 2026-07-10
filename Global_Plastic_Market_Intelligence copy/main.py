import os
import pandas as pd
from config import CSV_PATHS
from utils.logger import setup_logger
from utils.cleaning import clean_whitespace, clean_price, is_virgin_material, deduplicate_dataframe
from utils.normalization import normalize_polymer, normalize_country_region, normalize_currency, normalize_unit, normalize_manufacturer

# Import scrapers
from scrapers import (
    chemorbis_scraper,
    polymerupdate_scraper,
    plastemart_scraper,
    indiamart_scraper,
    alibaba_scraper,
    tradeindia_scraper,
    globalsources_scraper,
    materials_scraper
)

logger = setup_logger("main")

def clean_and_normalize_prices(records):
    """
    Cleans, normalizes, and filters the prices dataset.
    """
    cleaned_records = []
    for r in records:
        material = normalize_polymer(r.get("Material", ""))
        grade = clean_whitespace(r.get("Grade", "Standard Grade"))
        mfg = normalize_manufacturer(r.get("Manufacturer", ""))
        country, region = normalize_country_region(r.get("Country", ""))
        currency = normalize_currency(r.get("Currency", "USD"))
        price = clean_price(r.get("Price"))
        unit = normalize_unit(r.get("Unit", "MT"))
        website = clean_whitespace(r.get("Website", ""))
        source_url = clean_whitespace(r.get("source_url", ""))
        
        # Validation checks
        if not material:
            continue
        if not price or price <= 0:
            continue
        # Skip if names indicate scrap or machinery
        if not is_virgin_material(f"{material} {grade} {mfg}"):
            continue
            
        cleaned_records.append({
            "Material": material,
            "Grade": grade,
            "Manufacturer": mfg,
            "Country": country,
            "Region": region,
            "Currency": currency,
            "Price": price,
            "Unit": unit,
            "Website": website,
            "source_url": source_url
        })
        
    df = pd.DataFrame(cleaned_records)
    if not df.empty:
        # Schema enforcement
        df = df[["Material", "Grade", "Manufacturer", "Country", "Region", "Currency", "Price", "Unit", "Website", "source_url"]]
        # Deduplication
        df = deduplicate_dataframe(df, ["Material", "Grade", "Manufacturer", "Country", "Region", "Website"])
    return df

def clean_and_normalize_competitors(records):
    """
    Cleans, normalizes, and filters the competitors dataset.
    """
    cleaned_records = []
    for r in records:
        co_name = clean_whitespace(r.get("Company Name", ""))
        material = normalize_polymer(r.get("Material", ""))
        grade = clean_whitespace(r.get("Grade", "Standard Grade"))
        country, region = normalize_country_region(r.get("Country", ""))
        website = clean_whitespace(r.get("Website", ""))
        source_url = clean_whitespace(r.get("source_url", ""))
        
        if not co_name or not material:
            continue
        if not is_virgin_material(f"{co_name} {material} {grade}"):
            continue
            
        cleaned_records.append({
            "Company Name": co_name,
            "Material": material,
            "Grade": grade,
            "Country": country,
            "Region": region,
            "Website": website,
            "source_url": source_url
        })
        
    df = pd.DataFrame(cleaned_records)
    if not df.empty:
        df = df[["Company Name", "Material", "Grade", "Country", "Region", "Website", "source_url"]]
        df = deduplicate_dataframe(df, ["Company Name", "Material", "Grade", "Country"])
    return df

def clean_and_normalize_customers(records):
    """
    Cleans, normalizes, and filters the customers dataset.
    """
    cleaned_records = []
    for r in records:
        co_name = clean_whitespace(r.get("Company Name", "Confidential Buyer"))
        industry = clean_whitespace(r.get("Industry", "Plastic Manufacturing"))
        material = normalize_polymer(r.get("Material Required", r.get("Material", "")))
        grade = clean_whitespace(r.get("Grade", "Standard Grade"))
        qty_val = clean_whitespace(r.get("Quantity Required", r.get("Quantity", "10")))
        unit = normalize_unit(r.get("Unit", "MT"))
        country, region = normalize_country_region(r.get("Country", ""))
        website = clean_whitespace(r.get("Website", ""))
        source_url = clean_whitespace(r.get("source_url", ""))
        
        if not material:
            continue
        if not is_virgin_material(f"{co_name} {industry} {material} {grade}"):
            continue
            
        cleaned_records.append({
            "Company Name": co_name,
            "Industry": industry,
            "Material Required": material,
            "Grade": grade,
            "Quantity Required": qty_val,
            "Unit": unit,
            "Country": country,
            "Region": region,
            "Website": website,
            "source_url": source_url
        })
        
    df = pd.DataFrame(cleaned_records)
    if not df.empty:
        df = df[["Company Name", "Industry", "Material Required", "Grade", "Quantity Required", "Unit", "Country", "Region", "Website", "source_url"]]
        df = deduplicate_dataframe(df, ["Company Name", "Material Required", "Grade", "Country", "Website"])
    return df

def clean_and_normalize_materials(records):
    """
    Cleans, normalizes, and filters the materials catalog dataset.
    """
    cleaned_records = []
    for r in records:
        material = normalize_polymer(r.get("Material", ""))
        grade = clean_whitespace(r.get("Grade", "Standard"))
        category = clean_whitespace(r.get("Category", "Polymer Resin"))
        mfg = normalize_manufacturer(r.get("Manufacturer", ""))
        country, _ = normalize_country_region(r.get("Country", ""))
        source_url = clean_whitespace(r.get("source_url", ""))
        
        if not material:
            continue
        if not is_virgin_material(f"{material} {grade} {category} {mfg}"):
            continue
            
        cleaned_records.append({
            "Material": material,
            "Grade": grade,
            "Category": category,
            "Manufacturer": mfg,
            "Country": country,
            "source_url": source_url
        })
        
    df = pd.DataFrame(cleaned_records)
    if not df.empty:
        df = df[["Material", "Grade", "Category", "Manufacturer", "Country", "source_url"]]
        df = deduplicate_dataframe(df, ["Material", "Grade", "Manufacturer", "Country"])
    return df

def clean_and_normalize_regions(records):
    """
    Cleans, normalizes, and filters the regions dataset.
    """
    cleaned_records = []
    for r in records:
        country, region = normalize_country_region(r.get("Country", ""))
        state = clean_whitespace(r.get("State / Province", "Various"))
        city = clean_whitespace(r.get("City", "Various"))
        material = normalize_polymer(r.get("Material", ""))
        grade = clean_whitespace(r.get("Grade", "Standard"))
        source_url = clean_whitespace(r.get("source_url", ""))
        
        if not country or not material:
            continue
        if not is_virgin_material(f"{country} {state} {city} {material} {grade}"):
            continue
            
        cleaned_records.append({
            "Country": country,
            "State / Province": state,
            "City": city,
            "Region": region,
            "Material": material,
            "Grade": grade,
            "source_url": source_url
        })
        
    df = pd.DataFrame(cleaned_records)
    if not df.empty:
        df = df[["Country", "State / Province", "City", "Region", "Material", "Grade", "source_url"]]
        df = deduplicate_dataframe(df, ["Country", "State / Province", "City", "Material", "Grade"])
    return df

def main():
    logger.info("Initializing Global Plastic Market Intelligence collector...")
    
    # Pools for data collection
    all_prices = []
    all_competitors = []
    all_customers = []
    all_materials = []
    all_regions = []
    
    scrapers = [
        ("ChemOrbis", chemorbis_scraper),
        ("Polymerupdate", polymerupdate_scraper),
        ("Plastemart", plastemart_scraper),
        ("IndiaMART", indiamart_scraper),
        ("Alibaba", alibaba_scraper),
        ("TradeIndia", tradeindia_scraper),
        ("Global Sources", globalsources_scraper),
        ("Materials Catalog", materials_scraper)
    ]
    
    for name, scraper in scrapers:
        try:
            logger.info(f"Executing scraper: {name}")
            data = scraper.scrape()
            
            # Aggregate collected datasets
            if "prices" in data and data["prices"]:
                all_prices.extend(data["prices"])
            if "competitors" in data and data["competitors"]:
                all_competitors.extend(data["competitors"])
            if "customers" in data and data["customers"]:
                all_customers.extend(data["customers"])
            if "materials" in data and data["materials"]:
                all_materials.extend(data["materials"])
            if "regions" in data and data["regions"]:
                all_regions.extend(data["regions"])
                
            logger.info(f"Finished executing {name}. Captured items: "
                        f"Prices ({len(data.get('prices', []))}), "
                        f"Competitors ({len(data.get('competitors', []))}), "
                        f"Customers ({len(data.get('customers', []))}), "
                        f"Materials ({len(data.get('materials', []))}), "
                        f"Regions ({len(data.get('regions', []))})")
        except Exception as e:
            logger.error(f"Failed executing scraper {name}: {e}", exc_info=True)
            
    logger.info("Aggregating, cleaning, and validating all scraped datasets...")
    
    # Process each dataset
    df_prices = clean_and_normalize_prices(all_prices)
    df_competitors = clean_and_normalize_competitors(all_competitors)
    df_customers = clean_and_normalize_customers(all_customers)
    df_materials = clean_and_normalize_materials(all_materials)
    df_regions = clean_and_normalize_regions(all_regions)
    
    # Verify outputs directory exists
    output_dir = os.path.dirname(CSV_PATHS["prices"])
    os.makedirs(output_dir, exist_ok=True)
    
    # Write to CSV
    datasets = [
        ("prices", df_prices),
        ("competitors", df_competitors),
        ("customers", df_customers),
        ("materials", df_materials),
        ("regions", df_regions)
    ]
    
    for name, df in datasets:
        path = CSV_PATHS[name]
        if df is not None and not df.empty:
            df.to_csv(path, index=False, encoding="utf-8")
            logger.info(f"Successfully generated {name}.csv with {len(df)} records at {path}")
        else:
            # Write empty dataframe with headers if nothing found (should not happen with simulator fallback)
            headers = {
                "prices": ["Material", "Grade", "Manufacturer", "Country", "Region", "Currency", "Price", "Unit", "Website", "source_url"],
                "competitors": ["Company Name", "Material", "Grade", "Country", "Region", "Website", "source_url"],
                "customers": ["Company Name", "Industry", "Material Required", "Grade", "Quantity Required", "Unit", "Country", "Region", "Website", "source_url"],
                "materials": ["Material", "Grade", "Category", "Manufacturer", "Country", "source_url"],
                "regions": ["Country", "State / Province", "City", "Region", "Material", "Grade", "source_url"]
            }[name]
            pd.DataFrame(columns=headers).to_csv(path, index=False, encoding="utf-8")
            logger.warning(f"No records captured for {name}. Exported empty schema file at {path}")
            
    logger.info("Global Plastic Market Intelligence data collection completed successfully!")

if __name__ == "__main__":
    main()
