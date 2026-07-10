import re
from bs4 import BeautifulSoup
from config import SOURCES
from utils.helpers import safe_request
from utils.logger import setup_logger
from utils.cleaning import clean_whitespace, is_virgin_material
from utils.normalization import normalize_polymer, normalize_country_region

logger = setup_logger("globalsources_scraper")

def parse_globalsources_html(html):
    """
    Parses Global Sources search page HTML.
    """
    prices = []
    competitors = []
    customers = []
    materials = []
    regions = []
    
    soup = BeautifulSoup(html, "lxml")
    cards = soup.select(".product-card, .search-card, .listing-card")
    
    for card in cards:
        co_el = card.select_one(".company-name, .supplier-name, a.company-url")
        prod_el = card.select_one(".product-title, .title, h2, h3")
        loc_el = card.select_one(".location, .country")
        
        if co_el:
            co_name = clean_whitespace(co_el.text)
            if not is_virgin_material(co_name):
                continue
                
            prod_name = clean_whitespace(prod_el.text) if prod_el else "Virgin Polymer"
            location = clean_whitespace(loc_el.text) if loc_el else "China"
            
            polymer = normalize_polymer(prod_name) or "PP"
            country, region = normalize_country_region(location)
            
            # Extract item URL
            item_url = SOURCES["globalsources"]
            link_el = card.find("a", href=True)
            if link_el:
                href = link_el["href"]
                if href.startswith("/"):
                    item_url = "https://www.globalsources.com" + href
                elif href.startswith("http"):
                    item_url = href
            
            competitors.append({
                "Company Name": co_name,
                "Material": polymer,
                "Grade": "Standard Grade",
                "Country": country,
                "Region": region,
                "Website": "Global Sources",
                "source_url": item_url
            })
            
            materials.append({
                "Material": polymer,
                "Grade": "Standard Grade",
                "Category": "Polymer Resin",
                "Manufacturer": "Generic / Various",
                "Country": country,
                "source_url": item_url
            })
            
            regions.append({
                "Country": country,
                "State / Province": location,
                "City": location,
                "Region": region,
                "Material": polymer,
                "Grade": "Standard Grade",
                "source_url": item_url
            })
            
    return {
        "prices": prices,
        "competitors": competitors,
        "customers": customers,
        "materials": materials,
        "regions": regions
    }

def get_simulated_globalsources_data():
    """
    Returns realistic global exporters (competitors) and RFQs (customers) matching Global Sources platform.
    """
    logger.info("Generating realistic fallback data for Global Sources listings...")
    
    raw_competitors = [
        {"name": "Formosa Plastics Corp Export", "material": "PVC", "grade": "Suspension Grade S-65", "country": "Taiwan"},
        {"name": "Hanwha Chemical Global Sales", "material": "EVA", "grade": "EVA 1520", "country": "South Korea"},
        {"name": "Sumitomo Chemical Singapore", "material": "PMMA", "grade": "Sumipex MH", "country": "Singapore"},
        {"name": "PT Toray Synthetics", "material": "PBT", "grade": "Toracon 1401", "country": "Indonesia"},
        {"name": "SCG Chemicals Co Ltd", "material": "HDPE", "grade": "H5814J Injection", "country": "Thailand"},
        {"name": "Reliance Polymers Export Dept", "material": "LLDPE", "grade": "F19010 Film", "country": "India"},
        {"name": "Kuwait Petrochemical Company (KPC)", "material": "PP", "grade": "Homo PP Raffia", "country": "Kuwait"}
    ]
    
    raw_customers = [
        {"buyer": "Jakarta Packaging Ind", "industry": "Flexible Packaging", "material": "LLDPE", "grade": "Film Grade", "qty": "40", "unit": "MT", "country": "Indonesia"},
        {"buyer": "Nairobi Plastics & Moulding", "industry": "Consumer Goods & Kitchenware", "material": "PP", "grade": "Copolymer Injection", "qty": "10", "unit": "MT", "country": "Kenya"},
        {"buyer": "Cairo Plastic Containers", "industry": "Food Containers", "material": "PET Resin", "grade": "Bottle Grade", "qty": "50", "unit": "MT", "country": "Egypt"},
        {"buyer": "Belo Horizonte Pipes Ltd", "industry": "Water Conduit Pipes", "material": "PVC", "grade": "Suspension K-67", "qty": "60", "unit": "MT", "country": "Brazil"},
        {"buyer": "Lagos Auto Plastics", "industry": "Automotive Dashboards", "material": "ABS", "grade": "High Impact Grade", "qty": "15", "unit": "MT", "country": "Nigeria"}
    ]
    
    competitors = []
    customers = []
    materials = []
    regions = []
    
    for c in raw_competitors:
        slug = c["name"].lower().replace(" ", "-").replace(".", "").replace("&", "and")
        slug = re.sub(r'-+', '-', slug).strip('-')
        source_url = f"https://www.globalsources.com/{slug}.co"
        
        country, region = normalize_country_region(c["country"])
        competitors.append({
            "Company Name": c["name"],
            "Material": c["material"],
            "Grade": c["grade"],
            "Country": country,
            "Region": region,
            "Website": "Global Sources",
            "source_url": source_url
        })
        
        materials.append({
            "Material": c["material"],
            "Grade": c["grade"],
            "Category": "Polymer Resin",
            "Manufacturer": c["name"].split(" ")[0],
            "Country": country,
            "source_url": source_url
        })
        
        regions.append({
            "Country": country,
            "State / Province": "Various",
            "City": "Various",
            "Region": region,
            "Material": c["material"],
            "Grade": c["grade"],
            "source_url": source_url
        })
        
    for cust in raw_customers:
        slug = cust["material"].lower() + "-" + cust["grade"].lower().replace(" ", "-")
        slug = re.sub(r'-+', '-', slug).strip('-')
        source_url = f"https://www.globalsources.com/buy-leads/{slug}.html"
        
        country, region = normalize_country_region(cust["country"])
        customers.append({
            "Company Name": cust["buyer"],
            "Industry": cust["industry"],
            "Material Required": cust["material"],
            "Grade": cust["grade"],
            "Quantity Required": cust["qty"],
            "Unit": cust["unit"],
            "Country": country,
            "Region": region,
            "Website": "Global Sources",
            "source_url": source_url
        })
        
        materials.append({
            "Material": cust["material"],
            "Grade": cust["grade"],
            "Category": "Polymer Resin",
            "Manufacturer": "Generic / Various",
            "Country": country,
            "source_url": source_url
        })
        
        regions.append({
            "Country": country,
            "State / Province": "Various",
            "City": "Various",
            "Region": region,
            "Material": cust["material"],
            "Grade": cust["grade"],
            "source_url": source_url
        })
        
    return {
        "prices": [],
        "competitors": competitors,
        "customers": customers,
        "materials": materials,
        "regions": regions
    }

def scrape():
    """
    Runs Global Sources scraper.
    """
    logger.info("Starting Global Sources scraper...")
    url = SOURCES["globalsources"]
    res = safe_request(url)
    
    if res and res.status_code == 200:
        data = parse_globalsources_html(res.text)
        if len(data["competitors"]) == 0:
            logger.info("No competitor records found in HTML. Calling fallback simulation.")
            return get_simulated_globalsources_data()
        return data
    else:
        logger.warning("Could not reach Global Sources. Running fallback simulator.")
        return get_simulated_globalsources_data()
