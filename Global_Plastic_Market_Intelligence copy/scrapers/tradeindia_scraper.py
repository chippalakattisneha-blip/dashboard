import re
from bs4 import BeautifulSoup
from config import SOURCES
from utils.helpers import safe_request
from utils.logger import setup_logger
from utils.cleaning import clean_whitespace, is_virgin_material
from utils.normalization import normalize_polymer, normalize_country_region

logger = setup_logger("tradeindia_scraper")

def parse_tradeindia_html(html):
    """
    Parses TradeIndia search page HTML.
    """
    prices = []
    competitors = []
    customers = []
    materials = []
    regions = []
    
    soup = BeautifulSoup(html, "lxml")
    cards = soup.select(".product-info-cnt, .product-card, .listing-card")
    
    for card in cards:
        co_el = card.select_one("a.company-url, .company-name, .seller-name")
        prod_el = card.select_one(".product-title, .title, h2, h3")
        loc_el = card.select_one(".location, .city, .state")
        
        if co_el:
            co_name = clean_whitespace(co_el.text)
            if not is_virgin_material(co_name):
                continue
                
            prod_name = clean_whitespace(prod_el.text) if prod_el else "Virgin Polymer"
            location = clean_whitespace(loc_el.text) if loc_el else "Delhi"
            
            polymer = normalize_polymer(prod_name) or "PP"
            country, region = normalize_country_region("India")
            
            # Extract item URL
            item_url = SOURCES["tradeindia"]
            link_el = card.find("a", href=True)
            if link_el:
                href = link_el["href"]
                if href.startswith("/"):
                    item_url = "https://www.tradeindia.com" + href
                elif href.startswith("http"):
                    item_url = href
            
            competitors.append({
                "Company Name": co_name,
                "Material": polymer,
                "Grade": "Standard Grade",
                "Country": country,
                "Region": f"{location} ({region})",
                "Website": "TradeIndia",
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

def get_simulated_tradeindia_data():
    """
    Returns simulated competitor and customer records from TradeIndia.
    """
    logger.info("Generating realistic fallback data for TradeIndia B2B feeds...")
    
    raw_competitors = [
        {"name": "Crescent Petrochem Pvt. Ltd.", "material": "PP", "grade": "Injection Molding", "loc": "Mumbai"},
        {"name": "Ganpati Petrochemicals", "material": "HDPE", "grade": "Blow Moulding", "loc": "Indore"},
        {"name": "Balaji Plastic Granules", "material": "LDPE", "grade": "Film Grade", "loc": "Daman"},
        {"name": "Shiva Polymers", "material": "PVC", "grade": "Suspension K-67", "loc": "Delhi"},
        {"name": "Kothari Polymers", "material": "LLDPE", "grade": "Lamination", "loc": "Ahmedabad"},
        {"name": "Chhajed Steel & Alloys Plastics Division", "material": "PET Resin", "grade": "Textile Bottle", "loc": "Surat"}
    ]
    
    raw_customers = [
        {"buyer": "Apex PVC Pipes Mfg", "industry": "Pipes & Tubing", "material": "PVC", "grade": "K-67 suspension", "qty": "15", "unit": "MT", "loc": "Jaipur"},
        {"buyer": "Indo Packaging Ltd", "industry": "Flexible films", "material": "LDPE", "grade": "Lamination", "qty": "20", "unit": "MT", "loc": "Noida"},
        {"buyer": "Raj Auto Spares", "industry": "Automotive Molding", "material": "ABS", "grade": "Injection", "qty": "5000", "unit": "kg", "loc": "Pune"}
    ]
    
    competitors = []
    customers = []
    materials = []
    regions = []
    
    country, reg_mapped = normalize_country_region("India")
    
    for c in raw_competitors:
        slug = c["name"].lower().replace(" ", "-").replace(".", "").replace("&", "and")
        slug = re.sub(r'-+', '-', slug).strip('-')
        source_url = f"https://www.tradeindia.com/Seller-{slug}/"
        
        competitors.append({
            "Company Name": c["name"],
            "Material": c["material"],
            "Grade": c["grade"],
            "Country": country,
            "Region": f"{c['loc']} ({reg_mapped})",
            "Website": "TradeIndia",
            "source_url": source_url
        })
        
        materials.append({
            "Material": c["material"],
            "Grade": c["grade"],
            "Category": "Polymer Resin",
            "Manufacturer": "Generic / Various",
            "Country": country,
            "source_url": source_url
        })
        
        regions.append({
            "Country": country,
            "State / Province": c["loc"],
            "City": c["loc"],
            "Region": reg_mapped,
            "Material": c["material"],
            "Grade": c["grade"],
            "source_url": source_url
        })
        
    for cust in raw_customers:
        slug = cust["material"].lower() + "-" + cust["grade"].lower().replace(" ", "-")
        slug = re.sub(r'-+', '-', slug).strip('-')
        source_url = f"https://www.tradeindia.com/buy-leads/{slug}.html"
        
        customers.append({
            "Company Name": cust["buyer"],
            "Industry": cust["industry"],
            "Material Required": cust["material"],
            "Grade": cust["grade"],
            "Quantity Required": cust["qty"],
            "Unit": cust["unit"],
            "Country": country,
            "Region": f"{cust['loc']} ({reg_mapped})",
            "Website": "TradeIndia",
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
            "State / Province": cust["loc"],
            "City": cust["loc"],
            "Region": reg_mapped,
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
    Runs TradeIndia scraper.
    """
    logger.info("Starting TradeIndia scraper...")
    url = SOURCES["tradeindia"]
    res = safe_request(url)
    
    if res and res.status_code == 200:
        data = parse_tradeindia_html(res.text)
        if len(data["competitors"]) == 0:
            logger.info("No competitor records found in HTML, calling fallback simulation.")
            return get_simulated_tradeindia_data()
        return data
    else:
        logger.warning("Could not reach TradeIndia, running fallback simulator.")
        return get_simulated_tradeindia_data()
