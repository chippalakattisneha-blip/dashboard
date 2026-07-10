import re
from config import POLYMER_MAPPING, COUNTRY_TO_REGION, EXCLUSION_KEYWORDS
from utils.cleaning import clean_whitespace

def normalize_polymer(text):
    """
    Standardizes polymer names into one of the 16 target polymers.
    If another polymer is detected that is not in the list but appears to be a virgin polymer,
    it is returned in uppercase.
    """
    cleaned = clean_whitespace(text).lower()
    if not cleaned:
        return None

    # Check mapping first
    for target, aliases in POLYMER_MAPPING.items():
        for alias in aliases:
            # Match word boundaries or distinct keywords
            pattern = rf"\b{re.escape(alias)}\b"
            if re.search(pattern, cleaned):
                # Guard against pa6 matching inside pa66
                if target == "PA6" and "pa66" in cleaned:
                    continue
                return target

    # Dynamic detection: If it matches polymer name pattern (e.g., poly...) and not excluded
    poly_match = re.search(r"\b(poly[a-z]{3,20}|nylon\s*\d*|co-polymer|copolymer)\b", cleaned)
    if poly_match:
        detected = poly_match.group(1).upper()
        # Verify it is not an exclusion
        for kw in EXCLUSION_KEYWORDS:
            if kw in cleaned:
                return None
        return detected

    return None

def normalize_country_region(country_name):
    """
    Normalizes a country name and maps it to a standard Region.
    Returns (Normalized Country, Region).
    """
    cleaned = clean_whitespace(country_name)
    if not cleaned or cleaned.lower() in ["global", "unknown", "n/a", "null"]:
        return "International", "Global"

    # Quick exact/substring lookup in COUNTRY_TO_REGION
    cleaned_lower = cleaned.lower()
    for standard_country, region in COUNTRY_TO_REGION.items():
        if standard_country.lower() == cleaned_lower:
            # Map USA/UK to standard long forms
            std = "United States" if standard_country == "USA" else ("United Kingdom" if standard_country == "UK" else standard_country)
            return std, region
            
    for standard_country, region in COUNTRY_TO_REGION.items():
        if standard_country.lower() in cleaned_lower or cleaned_lower in standard_country.lower():
            std = "United States" if standard_country == "USA" else ("United Kingdom" if standard_country == "UK" else standard_country)
            return std, region

    # Default fallback: check if we can guess from common terms or mark as International/Global
    return cleaned, "International"

def normalize_currency(curr_str):
    """
    Cleans and standardizes currency codes.
    """
    cleaned = clean_whitespace(curr_str).upper()
    if not cleaned:
        return "USD"
    
    mapping = {
        "RS": "INR",
        "RUPEES": "INR",
        "RUPEE": "INR",
        "₹": "INR",
        "$": "USD",
        "US$": "USD",
        "€": "EUR",
        "EURO": "EUR",
        "RMB": "CNY",
        "YUAN": "CNY",
        "AED": "AED",
        "SAR": "SAR",
        "GBP": "GBP",
        "£": "GBP"
    }
    
    for symbol, code in mapping.items():
        if symbol in cleaned:
            return code
            
    return cleaned

def normalize_unit(unit_str):
    """
    Standardizes units to MT, kg, Ton, lbs, etc.
    """
    cleaned = clean_whitespace(unit_str).upper()
    if not cleaned:
        return "MT"
        
    if any(x in cleaned for x in ["MT", "M/T", "METRIC TON", "METRIC TONNE", "TONS", "TON", "TONNE"]):
        return "MT"
    if any(x in cleaned for x in ["KG", "KILOGRAM", "KGS"]):
        return "kg"
    if any(x in cleaned for x in ["LBS", "POUND", "LB"]):
        return "lbs"
        
    return cleaned

def normalize_manufacturer(mfg_str):
    """
    Standardizes polymer manufacturer names.
    """
    cleaned = clean_whitespace(mfg_str)
    if not cleaned or cleaned.lower() in ["generic", "unknown", "n/a", "null"]:
        return "Generic / Various"
        
    cleaned_lower = cleaned.lower()
    
    mapping = {
        "Reliance Industries": ["reliance", "ril"],
        "Haldia Petrochemicals": ["haldia", "hpl"],
        "Indian Oil Corp": ["iocl", "indian oil", "indianoil"],
        "ONGC Petro additions": ["opal", "ongc"],
        "HPCL-Mittal Energy": ["hmel", "hpcl-mittal", "hpcl mittal"],
        "Brahmaputra Cracker": ["bcpl", "brahmaputra"],
        "SABIC": ["sabic", "saudi basic"],
        "Dow Chemical": ["dow"],
        "LyondellBasell": ["lyondell", "basell"],
        "BASF": ["basf"],
        "Formosa Plastics": ["formosa"],
        "Sinopec": ["sinopec"],
        "LG Chem": ["lg chem", "lgchemical"],
        "Chevron Phillips": ["chevron", "cpchem"],
        "ExxonMobil": ["exxon"],
        "Borealis": ["borealis"],
        "Ineos": ["ineos"]
    }
    
    for std_name, aliases in mapping.items():
        for alias in aliases:
            if alias in cleaned_lower:
                return std_name
                
    return cleaned
