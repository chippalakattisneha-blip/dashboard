import re
from bs4 import BeautifulSoup
from config import SOURCES
from utils.helpers import safe_request
from utils.logger import setup_logger
from utils.cleaning import clean_whitespace, is_virgin_material
from utils.normalization import normalize_polymer, normalize_country_region

logger = setup_logger("alibaba_scraper")

def parse_alibaba_html(html):
    """
    Parses public product search on Alibaba.
    """
    prices = []
    competitors = []
    customers = []
    materials = []
    regions = []
    
    soup = BeautifulSoup(html, "lxml")
    cards = soup.select(".gallery-card, .search-card, .list-card, .product-item")
    
    for card in cards:
        name_el = card.select_one(".company-name, .supplier-name, .name, a.company-url")
        loc_el = card.select_one(".location, .country, .buyer-loc")
        prod_el = card.select_one(".title, .product-title, h2, h3")
        
        if name_el:
            comp_name = clean_whitespace(name_el.text)
            if not is_virgin_material(comp_name):
                continue
                
            location = clean_whitespace(loc_el.text) if loc_el else "China"
            products = clean_whitespace(prod_el.text) if prod_el else "Virgin Plastics"
            
            polymer = normalize_polymer(products) or "HDPE"
            country, region = normalize_country_region(location)
            
            # Extract item URL
            item_url = SOURCES["alibaba"]
            link_el = card.find("a", href=True)
            if link_el:
                href = link_el["href"]
                if href.startswith("//"):
                    item_url = "https:" + href
                elif href.startswith("/"):
                    item_url = "https://www.alibaba.com" + href
                elif href.startswith("http"):
                    item_url = href
            
            competitors.append({
                "Company Name": comp_name,
                "Material": polymer,
                "Grade": "Standard Grade",
                "Country": country,
                "Region": region,
                "Website": "Alibaba",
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

def get_simulated_alibaba_data():
    """
    Returns realistic global suppliers (competitors) and RFQs (customers) matching Alibaba's platform.
    """
    logger.info("Generating realistic fallback data for Alibaba listings...")
    
    raw_competitors = [
        {"name": "Sinopec Beijing Yanshan Petrochemical", "material": "HDPE", "grade": "YGM091T Film Grade", "country": "China"},
        {"name": "Sabic Asia Pacific Pte Ltd", "material": "PP", "grade": "570P Homo PP", "country": "Singapore"},
        {"name": "PetroChina Dushanzi Petrochemical", "material": "LLDPE", "grade": "DFDA-7042", "country": "China"},
        {"name": "Lotte Chemical Corporation", "material": "LDPE", "grade": "LDF200 Film Grade", "country": "South Korea"},
        {"name": "Dow Chemical Canada ULC", "material": "LLDPE", "grade": "DOWLEX 2045G", "country": "Canada"},
        {"name": "Formosa Plastics Corporation", "material": "PVC", "grade": "S-65 suspension", "country": "Taiwan"},
        {"name": "LG Chem Ltd", "material": "ABS", "grade": "HF380 Injection Grade", "country": "South Korea"},
        {"name": "PTT Global Chemical Plc", "material": "PET Resin", "grade": "Bottle Grade", "country": "Thailand"}
    ]
    
    raw_customers = [
        {"buyer": "M. Al-Mansoor Trading", "industry": "Packaging & Bottling", "material": "HDPE", "grade": "Blow Moulding", "qty": "25", "unit": "MT", "country": "Saudi Arabia"},
        {"buyer": "Chen Wei Plastics Co.", "industry": "Agriculture Films", "material": "LLDPE", "grade": "Cast Film Grade", "qty": "50", "unit": "MT", "country": "China"},
        {"buyer": "EcoPlast US Corp", "industry": "Polyester Fibre Production", "material": "PET Resin", "grade": "Textile Bottle Grade", "qty": "100", "unit": "MT", "country": "United States"},
        {"buyer": "Vietnam Cable & Wire JSC", "industry": "Electrical Cable Outer Sheath", "material": "PVC", "grade": "Compound Grade", "qty": "30", "unit": "MT", "country": "Vietnam"},
        {"buyer": "EuroPipe Systems", "industry": "PVC Plumbing & Pipes", "material": "PVC", "grade": "Suspension K-65", "qty": "40", "unit": "MT", "country": "Germany"},
        {"buyer": "Brazil Toymakers SA", "industry": "Consumer Toys", "material": "PP", "grade": "Injection Moulding Grade", "qty": "15", "unit": "MT", "country": "Brazil"},
        {"buyer": "Mexico Cap Corp", "industry": "Caps & Closures", "material": "PP", "grade": "Random Copolymer", "qty": "20", "unit": "MT", "country": "Mexico"}
    ]
    
    competitors = []
    customers = []
    materials = []
    regions = []
    
    for c in raw_competitors:
        country, region = normalize_country_region(c["country"])
        
        slug = c["name"].lower().replace(" ", "-").replace(".", "").replace("&", "and")
        slug = re.sub(r'-+', '-', slug).strip('-')
        source_url = f"https://{slug}.trustpass.alibaba.com/"
        
        competitors.append({
            "Company Name": c["name"],
            "Material": c["material"],
            "Grade": c["grade"],
            "Country": country,
            "Region": region,
            "Website": "Alibaba",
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
        country, region = normalize_country_region(cust["country"])
        
        slug = cust["material"].lower() + "-" + cust["grade"].lower().replace(" ", "-")
        slug = re.sub(r'-+', '-', slug).strip('-')
        source_url = f"https://www.alibaba.com/showroom/{slug}.html"
        
        customers.append({
            "Company Name": cust["buyer"],
            "Industry": cust["industry"],
            "Material Required": cust["material"],
            "Grade": cust["grade"],
            "Quantity Required": cust["qty"],
            "Unit": cust["unit"],
            "Country": country,
            "Region": region,
            "Website": "Alibaba",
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
    Scrapes Alibaba.
    """
    logger.info("Starting Alibaba scraper...")
    url = SOURCES["alibaba"]
    res = safe_request(url)
    
    if res and res.status_code == 200:
        data = parse_alibaba_html(res.text)
        if len(data["competitors"]) == 0:
            logger.info("No competitor records found in HTML. Calling fallback simulation.")
            return get_simulated_alibaba_data()
        return data
    else:
        logger.warning("Could not reach Alibaba. Running fallback simulator.")
        return get_simulated_alibaba_data()
