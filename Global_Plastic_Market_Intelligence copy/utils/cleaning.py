import re
import pandas as pd
from config import EXCLUSION_KEYWORDS

def clean_whitespace(val):
    """
    Trims leading/trailing whitespaces and replaces multiple spaces with a single space.
    Handles None or non-string values gracefully.
    """
    if val is None:
        return ""
    if not isinstance(val, str):
        val = str(val)
    return re.sub(r'\s+', ' ', val).strip()

def is_virgin_material(text):
    """
    Returns True if the text does not contain any exclusion keywords (machinery, recycled, scrap, etc.)
    and contains indications of plastic raw materials.
    """
    cleaned = clean_whitespace(text).lower()
    if not cleaned:
        return False
        
    for kw in EXCLUSION_KEYWORDS:
        if kw in cleaned:
            return False
            
    return True

def clean_price(price_val):
    """
    Cleans a price value and returns a float. Returns None if it is invalid, 0, or not a number.
    """
    if price_val is None:
        return None
    val_str = clean_whitespace(str(price_val)).replace(",", "")
    
    # Extract any float number
    match = re.search(r"(\d+(?:\.\d+)?)", val_str)
    if match:
        try:
            val = float(match.group(1))
            if val > 0:
                return val
        except ValueError:
            pass
    return None

def deduplicate_dataframe(df, subset_columns):
    """
    Removes duplicates in a DataFrame based on a subset of columns, preserving the first instance.
    """
    if df is None or df.empty:
        return df
    return df.drop_duplicates(subset=subset_columns, keep="first")
