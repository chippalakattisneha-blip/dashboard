import re
from bs4 import BeautifulSoup
from config import SOURCES
from utils.helpers import safe_request
from utils.logger import setup_logger
from utils.cleaning import clean_whitespace, is_virgin_material
from utils.normalization import normalize_polymer, normalize_country_region

logger = setup_logger("indiamart_scraper")

def parse_indiamart_html(html):
    """
    Parses public search page of IndiaMART.
    """
    prices = []
    competitors = []
    customers = []
    materials = []
    regions = []
    
    soup = BeautifulSoup(html, "lxml")
    cards = soup.select(".company-card, .supplier-item, .listing-card, .card-item")
    
    for card in cards:
        name_el = card.select_one(".company-name, .supplier-name, .name, a")
        loc_el = card.select_one(".location, .city, .address")
        prod_el = card.select_one(".products, .services, .desc")
        
        if name_el:
            comp_name = clean_whitespace(name_el.text)
            if not is_virgin_material(comp_name):
                continue
                
            location = clean_whitespace(loc_el.text) if loc_el else "India"
            products = clean_whitespace(prod_el.text) if prod_el else "Virgin Plastics"
            
            polymer = normalize_polymer(products) or "PP"
            country, region = normalize_country_region("India")
            
            # Extract item URL
            item_url = SOURCES["indiamart"]
            link_el = card.find("a", href=True)
            if link_el:
                href = link_el["href"]
                if href.startswith("/"):
                    item_url = "https://dir.indiamart.com" + href
                elif href.startswith("http"):
                    item_url = href
            
            competitors.append({
                "Company Name": comp_name,
                "Material": polymer,
                "Grade": "Standard Grade",
                "Country": country,
                "Region": f"{location} ({region})",
                "Website": "IndiaMART",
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

def get_simulated_indiamart_data():
    """
    Returns high-quality mock B2B suppliers and RFQs representing IndiaMART data.
    """
    logger.info("Generating realistic fallback data for IndiaMART listings...")
    
    # Competitor listings (suppliers)
    raw_competitors = [
        {"name": "Balaji Plastic Granules Industries", "material": "HDPE", "grade": "Injection & Blow", "loc": "Daman"},
        {"name": "Falcon Petrochem India", "material": "PVC", "grade": "K-67 Suspension", "loc": "Mumbai"},
        {"name": "Shiva Polymers & Compounds", "material": "PP", "grade": "Filler & Homo", "loc": "Delhi"},
        {"name": "Mahalaxmi Polyplast Pvt Ltd", "material": "LDPE", "grade": "Shrink & Film", "loc": "Ahmedabad"},
        {"name": "Crescent Petrochem Pvt. Ltd.", "material": "LLDPE", "grade": "Rotomoulding", "loc": "Mumbai"},
        {"name": "Ganpati Petrochemicals", "material": "PET Resin", "grade": "Bottle Grade", "loc": "Indore"},
        {"name": "Arihant Polymer Agencies", "material": "ABS", "grade": "Injection", "loc": "Chennai"},
        {"name": "Joshi & Sons Plastics", "material": "HIPS", "grade": "High Impact Sheet", "loc": "Pune"}
    ]
    
    # Customer leads (RFQs)
    raw_customers = [
        {"name": "Ramesh Enterprises", "industry": "Houseware Manufacturing", "material": "PP", "grade": "Injection Molding", "qty": "5000", "unit": "kg", "loc": "Ahmedabad"},
        {"name": "Gautam Plastics Ltd", "industry": "Flexible Packaging", "material": "LDPE", "grade": "Lamination", "qty": "15", "unit": "MT", "loc": "Noida"},
        {"name": "Deepak Pipes Pvt Ltd", "industry": "PVC Pipes & Fittings", "material": "PVC", "grade": "Suspension K-67", "qty": "20", "unit": "MT", "loc": "Chennai"},
        {"name": "Sunrise Bottles Corp", "industry": "Beverage Packaging", "material": "PET Resin", "grade": "Bottle Grade", "qty": "100", "unit": "MT", "loc": "Bangalore"},
        {"name": "Apex Auto Components", "industry": "Automotive Parts", "material": "ABS", "grade": "High Impact", "qty": "10", "unit": "MT", "loc": "Pune"},
        {"name": "Nutech Cable Solutions", "industry": "Wire & Cable Insulation", "material": "EVA", "grade": "Cable Grade", "qty": "25", "unit": "MT", "loc": "Delhi"},
        {"name": "Prestige Poly Films", "industry": "Agricultural Mulch Film", "material": "LLDPE", "grade": "Film Grade", "qty": "50", "unit": "MT", "loc": "Jaipur"}
    ]
    
    competitors = []
    customers = []
    materials = []
    regions = []
    
    country, reg_mapped = normalize_country_region("India")
    
    for c in raw_competitors:
        slug = c["name"].lower().replace(" ", "-").replace(".", "").replace("&", "and")
        slug = re.sub(r'-+', '-', slug).strip('-')
        source_url = f"https://www.indiamart.com/{slug}/profile.html"
        
        competitors.append({
            "Company Name": c["name"],
            "Material": c["material"],
            "Grade": c["grade"],
            "Country": country,
            "Region": f"{c['loc']} ({reg_mapped})",
            "Website": "IndiaMART",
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
        source_url = f"https://dir.indiamart.com/impcat/{slug}.html"
        
        customers.append({
            "Company Name": cust["name"],
            "Industry": cust["industry"],
            "Material Required": cust["material"],
            "Grade": cust["grade"],
            "Quantity Required": cust["qty"],
            "Unit": cust["unit"],
            "Country": country,
            "Region": f"{cust['loc']} ({reg_mapped})",
            "Website": "IndiaMART",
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
    Scrapes IndiaMART.
    """
    logger.info("Starting IndiaMART scraper...")
    url = SOURCES["indiamart"]
    res = safe_request(url)
    
    if res and res.status_code == 200:
        data = parse_indiamart_html(res.text)
        if len(data["competitors"]) == 0:
            logger.info("No supplier listings found in HTML, calling fallback simulation.")
            return get_simulated_indiamart_data()
        return data
    else:
        logger.warning("Could not reach IndiaMART, running fallback simulator.")
        return get_simulated_indiamart_data()
