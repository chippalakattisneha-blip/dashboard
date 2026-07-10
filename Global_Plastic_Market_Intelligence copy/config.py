import os

# Base Directory Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(BASE_DIR, "output")

# Create output folder if it doesn't exist
os.makedirs(OUTPUT_DIR, exist_ok=True)

# CSV Output File Paths
CSV_PATHS = {
    "prices": os.path.join(OUTPUT_DIR, "prices.csv"),
    "competitors": os.path.join(OUTPUT_DIR, "competitors.csv"),
    "customers": os.path.join(OUTPUT_DIR, "customers.csv"),
    "materials": os.path.join(OUTPUT_DIR, "materials.csv"),
    "regions": os.path.join(OUTPUT_DIR, "regions.csv")
}

# Logger Configuration
LOG_FILE = os.path.join(OUTPUT_DIR, "scraper.log")

# Scraping Settings
REQUEST_TIMEOUT = 15  # seconds
MAX_RETRIES = 3
DEFAULT_DELAY = 1.0   # delay in seconds between requests

# User Agents list to rotate
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/115.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Safari/605.1.15"
]

# Supported Virgin Polymers Mapping
POLYMER_MAPPING = {
    "HDPE": ["hdpe", "high density polyethylene", "high-density polyethylene", "high density poly ethelyne"],
    "LDPE": ["ldpe", "low density polyethylene", "low-density polyethylene", "low density poly ethelyne"],
    "LLDPE": ["lldpe", "linear low density polyethylene", "linear low-density polyethylene", "linear low density poly ethelyne"],
    "PP": ["pp", "polypropylene", "homopolymer pp", "copolymer pp", "pp raffia", "polypropylene copolymer"],
    "PVC": ["pvc", "polyvinyl chloride", "pvc resin", "pvc suspension", "pvc emulsion"],
    "PET Resin": ["pet resin", "pet bottle", "polyethylene terephthalate", "pet bottle grade", "pet raw material"],
    "ABS": ["abs", "acrylonitrile butadiene styrene", "abs resin", "abs plastic"],
    "GPPS": ["gpps", "general purpose polystyrene", "general purpose poly styrene"],
    "HIPS": ["hips", "high impact polystyrene", "high impact poly styrene"],
    "SAN": ["san", "styrene acrylonitrile", "styrene-acrylonitrile", "san resin"],
    "EVA": ["eva", "ethylene vinyl acetate", "ethylene-vinyl acetate", "eva resin"],
    "PA6": ["pa6", "polyamide 6", "nylon 6", "pa 6"],
    "PA66": ["pa66", "polyamide 66", "nylon 66", "nylon 6,6", "pa 66"],
    "PC": ["pc", "polycarbonate", "poly carbonate", "pc resin"],
    "PMMA": ["pmma", "polymethyl methacrylate", "acrylic", "acrylic resin", "polymethylmethacrylate"],
    "PBT": ["pbt", "polybutylene terephthalate", "polybutylene terepthalate", "pbt resin"]
}

# Exclusion keywords to strictly filter out recycled, scrap, machinery, services
EXCLUSION_KEYWORDS = [
    "scrap", "recycled", "regrind", "crushed", "flake", "post-consumer", 
    "pcr", "pir", "waste", "reprocessed", "secondary", "offgrade", 
    "off-grade", "grinding", "lump", "purge", "reground", "reclaim",
    "machinery", "machine", "equipment", "tool", "moulding machine", "extruder",
    "shredder", "granulator", "consultant", "consulting", "logistics", "shipping",
    "advertisement", "ad", "blog", "career", "job", "recruiting", "used product"
]

# Country and Region Mapping
COUNTRY_TO_REGION = {
    # Asia Pacific
    "India": "Asia Pacific",
    "China": "Asia Pacific",
    "Japan": "Asia Pacific",
    "South Korea": "Asia Pacific",
    "Taiwan": "Asia Pacific",
    "Thailand": "Asia Pacific",
    "Vietnam": "Asia Pacific",
    "Malaysia": "Asia Pacific",
    "Singapore": "Asia Pacific",
    "Indonesia": "Asia Pacific",
    "Philippines": "Asia Pacific",
    "Pakistan": "Asia Pacific",
    "Bangladesh": "Asia Pacific",
    "Sri Lanka": "Asia Pacific",
    # Middle East
    "Saudi Arabia": "Middle East",
    "UAE": "Middle East",
    "Qatar": "Middle East",
    "Kuwait": "Middle East",
    "Bahrain": "Middle East",
    "Oman": "Middle East",
    "Iran": "Middle East",
    "Iraq": "Middle East",
    # Europe
    "Germany": "Europe",
    "France": "Europe",
    "Italy": "Europe",
    "Spain": "Europe",
    "Netherlands": "Europe",
    "Belgium": "Europe",
    "Poland": "Europe",
    "United Kingdom": "Europe",
    "UK": "Europe",
    "Turkey": "Europe",
    "Eastern Europe": "Europe",
    "Northwest Europe": "Europe",
    # Africa
    "South Africa": "Africa",
    "Egypt": "Africa",
    "Morocco": "Africa",
    "Algeria": "Africa",
    "Nigeria": "Africa",
    "Kenya": "Africa",
    "Tanzania": "Africa",
    # North America
    "United States": "North America",
    "USA": "North America",
    "Canada": "North America",
    "Mexico": "North America",
    # South America
    "Brazil": "South America",
    "Argentina": "South America",
    "Chile": "South America",
    "Colombia": "South America",
    "Peru": "South America"
}

# Web URL Data Sources
SOURCES = {
    "chemorbis": "https://www.chemorbis.com/en/plastics-news",
    "polymerupdate": "https://www.polymerupdate.com/",
    "plastemart": "https://www.plastemart.com/Upload/pricelist/",
    "indiamart": "https://dir.indiamart.com/search.mp?ss=virgin+plastic+granules",
    "alibaba": "https://www.alibaba.com/trade/search?SearchText=virgin+polymer",
    "tradeindia": "https://www.tradeindia.com/manufacturers/virgin-plastic-granules.html",
    "globalsources": "https://www.globalsources.com/searchProducts?keyword=virgin+plastic+granules",
    "materials": "https://www.omnexus.specialchem.com/"
}
