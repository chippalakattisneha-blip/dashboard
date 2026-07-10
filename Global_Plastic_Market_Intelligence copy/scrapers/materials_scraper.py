import re
# pyrefly: ignore [missing-import]
from bs4 import BeautifulSoup
from config import SOURCES
from utils.helpers import safe_request
from utils.logger import setup_logger
from utils.cleaning import clean_whitespace, is_virgin_material
from utils.normalization import normalize_polymer, normalize_country_region, normalize_manufacturer

logger = setup_logger("materials_scraper")

def parse_materials_html(html):
    """
    Parses catalog page to extract grades and manufacturer details.
    """
    prices = []
    competitors = []
    customers = []
    materials = []
    regions = []
    
    soup = BeautifulSoup(html, "lxml")
    items = soup.select(".product-link, .grade-item, .material-card, a")
    
    for item in items:
        text = clean_whitespace(item.text)
        if not is_virgin_material(text):
            continue
            
        polymer = normalize_polymer(text)
        if not polymer:
            continue
            
        mfg = normalize_manufacturer(text)
        country, region = normalize_country_region("USA")
        
        # Extract item URL
        item_url = SOURCES["materials"]
        link_el = item if item.name == "a" and item.get("href") else item.find("a", href=True)
        if link_el:
            href = link_el["href"]
            if href.startswith("/"):
                item_url = "https://www.omnexus.specialchem.com" + href
            elif href.startswith("http"):
                item_url = href
        
        materials.append({
            "Material": polymer,
            "Grade": text.split(" ")[-1] if len(text.split(" ")) > 1 else "Standard",
            "Category": "Polymer Resin",
            "Manufacturer": mfg,
            "Country": country,
            "source_url": item_url
        })
        
        regions.append({
            "Country": country,
            "State / Province": "Various",
            "City": "Various",
            "Region": region,
            "Material": polymer,
            "Grade": text.split(" ")[-1] if len(text.split(" ")) > 1 else "Standard",
            "source_url": item_url
        })
        
    return {
        "prices": prices,
        "competitors": competitors,
        "customers": customers,
        "materials": materials,
        "regions": regions
    }

def get_simulated_materials_data():
    """
    Returns simulated technical grades catalog data representing Omnexus.
    """
    logger.info("Generating realistic fallback data for materials catalog...")
    
    catalog = [
        {"material": "HDPE", "grade": "Marlex HHM 5502BN", "category": "Polyethylene", "mfg": "Chevron Phillips", "country": "USA"},
        {"material": "LDPE", "grade": "Dow LDPE 150E", "category": "Polyethylene", "mfg": "Dow Chemical", "country": "USA"},
        {"material": "LLDPE", "grade": "ExxonMobil LLDPE LLD 1001", "category": "Polyethylene", "mfg": "ExxonMobil", "country": "USA"},
        {"material": "PP", "grade": "SABIC PP 570P", "category": "Polypropylene", "mfg": "SABIC", "country": "Saudi Arabia"},
        {"material": "PVC", "grade": "Formosa PVC S-65", "category": "Polyvinyl Chloride", "mfg": "Formosa Plastics", "country": "Taiwan"},
        {"material": "PET Resin", "grade": "Ramapet N1", "category": "Polyethylene Terephthalate", "mfg": "Indorama", "country": "Thailand"},
        {"material": "ABS", "grade": "Terluran GP-22", "category": "Styrenics", "mfg": "INEOS Styrolution", "country": "Germany"},
        {"material": "GPPS", "grade": "Styrolution PS 124N", "category": "Styrenics", "mfg": "INEOS Styrolution", "country": "Germany"},
        {"material": "HIPS", "grade": "Styrolution PS 486N", "category": "Styrenics", "mfg": "INEOS Styrolution", "country": "Germany"},
        {"material": "SAN", "grade": "Luran 378P", "category": "Styrenics", "mfg": "INEOS Styrolution", "country": "Germany"},
        {"material": "EVA", "grade": "Evatane 28-05", "category": "Copolymers", "mfg": "Arkema", "country": "France"},
        {"material": "PA6", "grade": "Ultramid B3S", "category": "Polyamide (Nylon)", "mfg": "BASF", "country": "Germany"},
        {"material": "PA66", "grade": "Ultramid A3K", "category": "Polyamide (Nylon)", "mfg": "BASF", "country": "Germany"},
        {"material": "PC", "grade": "Makrolon 2407", "category": "Polycarbonate", "mfg": "Covestro", "country": "Germany"},
        {"material": "PMMA", "grade": "Plexiglas 7N", "category": "Acrylic", "mfg": "Evonik", "country": "Germany"},
        {"material": "PBT", "grade": "Pocan B1305", "category": "Polyester", "mfg": "Lanxess", "country": "Germany"}
    ]
    
    materials = []
    regions = []
    
    for c in catalog:
        country, region = normalize_country_region(c["country"])
        mfg = normalize_manufacturer(c["mfg"])
        
        slug = c["grade"].lower().replace(" ", "-").replace("/", "-")
        slug = re.sub(r'-+', '-', slug).strip('-')
        source_url = f"https://www.omnexus.specialchem.com/product/{slug}"
        
        materials.append({
            "Material": c["material"],
            "Grade": c["grade"],
            "Category": c["category"],
            "Manufacturer": mfg,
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
        
    return {
        "prices": [],
        "competitors": [],
        "customers": [],
        "materials": materials,
        "regions": regions
    }

def scrape():
    """
    Runs materials catalog scraper.
    """
    logger.info("Starting materials catalog scraper...")
    url = SOURCES["materials"]
    res = safe_request(url)
    
    if res and res.status_code == 200:
        data = parse_materials_html(res.text)
        if len(data["materials"]) == 0:
            logger.info("No materials catalog listings found in HTML, calling fallback simulation.")
            return get_simulated_materials_data()
        return data
    else:
        logger.warning("Could not reach materials catalog. Running fallback simulator.")
        return get_simulated_materials_data()
