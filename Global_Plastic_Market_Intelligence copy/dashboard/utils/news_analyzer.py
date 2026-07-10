import re
from collections import Counter
from urllib.parse import urlparse

# Sentiment word banks optimized for market news
POSITIVE_WORDS = {
    'rise', 'rises', 'rising', 'rose', 'upward', 'increase', 'increases', 'increasing', 'increased',
    'bullish', 'strong', 'strengthen', 'strengthens', 'strengthening', 'strengthened', 'growth',
    'high', 'higher', 'highest', 'gain', 'gains', 'gaining', 'gained', 'surge', 'surges', 'surged',
    'recovery', 'recover', 'recovers', 'recovering', 'recovered', 'positive', 'optimistic', 'boost',
    'boosted', 'improve', 'improves', 'improving', 'improved', 'rally', 'rallies', 'rallied', 'stabilize',
    'stabilized', 'stabilizing', 'stabilization', 'demand', 'tight', 'tightness'
}

NEGATIVE_WORDS = {
    'fall', 'falls', 'falling', 'fell', 'downward', 'decrease', 'decreases', 'decreasing', 'decreased',
    'bearish', 'weak', 'weaken', 'weakens', 'weakening', 'weakened', 'decline', 'declines', 'declining',
    'declined', 'low', 'lower', 'lowest', 'loss', 'losses', 'losing', 'lost', 'slump', 'slumps',
    'slumped', 'drop', 'drops', 'dropped', 'plunge', 'plunges', 'plunged', 'negative', 'pessimistic',
    'slowdown', 'slow', 'slows', 'slowing', 'slowed', 'contraction', 'contracting', 'curb', 'curbed',
    'oversupply', 'glut', 'sluggish', 'soft', 'soften', 'softened', 'softening'
}

# Stop words list for keyword trending extraction
STOP_WORDS = {
    'i', 'me', 'my', 'myself', 'we', 'our', 'ours', 'ourselves', 'you', "you're", "you've", "you'll", "you'd",
    'your', 'yours', 'yourself', 'yourselves', 'he', 'him', 'his', 'himself', 'she', "she's", 'her', 'hers',
    'herself', 'it', "it's", 'its', 'itself', 'they', 'them', 'their', 'theirs', 'themselves', 'what', 'which',
    'who', 'whom', 'this', 'that', "that'll", 'these', 'those', 'am', 'is', 'are', 'was', 'were', 'be', 'been',
    'being', 'have', 'has', 'had', 'having', 'do', 'does', 'did', 'doing', 'a', 'an', 'the', 'and', 'but', 'if',
    'or', 'because', 'as', 'until', 'while', 'of', 'at', 'by', 'for', 'with', 'about', 'against', 'between',
    'into', 'through', 'during', 'before', 'after', 'above', 'below', 'to', 'from', 'up', 'down', 'in', 'out',
    'on', 'off', 'over', 'under', 'again', 'further', 'then', 'once', 'here', 'there', 'when', 'where', 'why',
    'how', 'all', 'any', 'both', 'each', 'few', 'more', 'most', 'other', 'some', 'such', 'no', 'nor', 'not',
    'only', 'own', 'same', 'so', 'than', 'too', 'very', 's', 't', 'can', 'will', 'just', 'don', "don't", 'should',
    "should've", 'now', 'd', 'll', 'm', 'o', 're', 've', 'y', 'ain', 'aren', "aren't", 'couldn', "couldn't",
    'didn', "didn't", 'doesn', "doesn't", 'hadn', "hadn't", 'hasn', "hasn't", 'haven', "haven't", 'isn', "isn't",
    'ma', 'mightn', "mightn't", 'mustn', "mustn't", 'needn', "needn't", 'shan', "shan't", 'shouldn', "shouldn't",
    'wasn', "wasn't", 'weren', "weren't", 'won', "won't", 'wouldn', "wouldn't", 'also', 'would', 'could', 'market',
    'industry', 'plastics', 'plastic', 'news', 'report', 'said', 'new', 'data', 'one', 'two', 'three', 'prices',
    'price', 'first', 'last', 'per', 'us', 'ton', 'tons', 'website', 'update', 'week', 'month', 'year', 'many',
    'recycled', 'recycling', 'materials', 'material', 'product', 'production', 'producers', 'producer', 'company',
    'companies', 'july', 'june', 'may', 'april', 'march', 'february', 'january', 'august', 'september', 'october',
    'november', 'december', 'since', 'due', 'recent', 'reports', 'shows', 'shown', 'showed', 'another', 'still'
}

# Country and region mappings
COUNTRY_REGION_MAP = {
    "India": "Asia/Pacific",
    "China": "Asia/Pacific",
    "Thailand": "Asia/Pacific",
    "Vietnam": "Asia/Pacific",
    "Japan": "Asia/Pacific",
    "South Korea": "Asia/Pacific",
    "Taiwan": "Asia/Pacific",
    "Malaysia": "Asia/Pacific",
    "Indonesia": "Asia/Pacific",
    "Singapore": "Asia/Pacific",
    "USA": "North America",
    "United States": "North America",
    "Canada": "North America",
    "Mexico": "North America",
    "Germany": "Europe",
    "Belgium": "Europe",
    "Italy": "Europe",
    "France": "Europe",
    "Netherlands": "Europe",
    "Spain": "Europe",
    "UK": "Europe",
    "United Kingdom": "Europe",
    "Brazil": "South America",
    "Argentina": "South America",
    "Saudi Arabia": "Middle East",
    "UAE": "Middle East",
    "Turkey": "Middle East",
    "Iran": "Middle East",
    "Egypt": "Africa",
    "South Africa": "Africa"
}

# Regex to find candidate company names ending in specific indicator words
COMPANY_SUFFIX_REGEX = re.compile(
    r'\b([A-Z][a-zA-Z0-9\-\.\&]*(?:\s+[A-Z][a-zA-Z0-9\-\.\&]*){0,3})\s+(Corp|Ltd|Inc|Group|AG|LLC|Chemicals|Plastics|Polymers|Partners|Services)\b'
)

def extract_source_from_url(url):
    """
    Extracts a readable source name from a URL string.
    """
    if not url:
        return "ASPL Price & News"
    
    try:
        domain = urlparse(url).netloc.lower()
        if "resource-recycling.com" in domain:
            return "Resource Recycling"
        if "chemorbis" in domain:
            return "ChemOrbis"
        if "polymerupdate" in domain:
            return "PolymerUpdate"
        if "plastemart" in domain:
            return "Plastemart"
        if "plasticsnews" in domain:
            return "Plastics News"
        
        # Clean domain fallback
        cleaned = domain.replace("www.", "")
        parts = cleaned.split(".")
        if len(parts) > 0:
            return parts[0].capitalize()
        return cleaned
    except Exception:
        return "ASPL Price & News"

def extract_materials(text):
    """
    Scans text to identify polymer materials.
    Returns a list of unique materials found.
    """
    if not text or not isinstance(text, str):
        return []
    
    polymers = ["HDPE", "LDPE", "LLDPE", "PP", "PVC", "PET", "ABS", "PS"]
    text_upper = text.upper()
    found = []
    
    for p in polymers:
        if re.search(r'\b' + re.escape(p) + r'\b', text_upper):
            found.append(p)
            
    # Map full chemical names to abbreviations
    full_names = {
        "POLYPROPYLENE": "PP",
        "POLYVINYL CHLORIDE": "PVC",
        "POLYETHYLENE": "HDPE",  # Fallback to PE category or general
        "ACRYLONITRILE BUTADIENE STYRENE": "ABS",
        "POLYSTYRENE": "PS",
        "POLYETHYLENE TEREPHTHALATE": "PET"
    }
    
    for full_name, short_name in full_names.items():
        if full_name in text_upper and short_name not in found:
            # If it's polyethylene, try to narrow down to HDPE/LDPE/LLDPE
            if short_name == "HDPE":
                if "HIGH DENSITY" in text_upper and "HDPE" not in found:
                    found.append("HDPE")
                elif "LOW DENSITY" in text_upper and "LDPE" not in found:
                    found.append("LDPE")
                elif "LINEAR LOW" in text_upper and "LLDPE" not in found:
                    found.append("LLDPE")
                elif "HDPE" not in found and "LDPE" not in found and "LLDPE" not in found:
                    found.append("HDPE")  # Default to HDPE/PE
            else:
                found.append(short_name)
                
    return found

def extract_countries_and_regions(text):
    """
    Scans text to identify countries and regions mentioned.
    Returns (countries_list, regions_list).
    """
    if not text or not isinstance(text, str):
        return [], []
    
    countries_found = set()
    regions_found = set()
    
    # Check for direct country matches
    for country, region in COUNTRY_REGION_MAP.items():
        # Match word boundaries case insensitively
        pattern = r'\b' + re.escape(country) + r'\b'
        if re.search(pattern, text, re.IGNORECASE):
            countries_found.add(country)
            regions_found.add(region)
            
    # Check for direct region names in text
    regions = ["Asia/Pacific", "North America", "Europe", "South America", "Middle East", "Africa"]
    for reg in regions:
        pattern = r'\b' + re.escape(reg) + r'\b'
        if re.search(pattern, text, re.IGNORECASE):
            regions_found.add(reg)
            
    # Standard fallback replacements if specific ones are found
    if "United States" in countries_found and "USA" in countries_found:
        countries_found.remove("United States")  # De-duplicate
    if "United Kingdom" in countries_found and "UK" in countries_found:
        countries_found.remove("United Kingdom")
        
    return list(countries_found), list(regions_found)

def extract_entities(text, known_mfgs=None, known_comps=None):
    """
    Extracts company and manufacturer names mentioned in text.
    Cross references with lists of known companies from databases.
    """
    if not text or not isinstance(text, str):
        return []
    
    companies_found = set()
    
    # 1. Look for known manufacturers/competitors
    if known_mfgs:
        for mfg in known_mfgs:
            if len(mfg) > 3 and mfg.lower() in text.lower():
                companies_found.add(mfg)
    if known_comps:
        for comp in known_comps:
            if len(comp) > 3 and comp.lower() in text.lower():
                companies_found.add(comp)
                
    # 2. Extract using regex patterns (capitalized words ending in Corp, Inc, etc.)
    matches = COMPANY_SUFFIX_REGEX.findall(text)
    for match in matches:
        entity_name = f"{match[0]} {match[1]}".strip()
        # Clean up double spaces or trailing punctuation
        entity_name = re.sub(r'\s+', ' ', entity_name)
        # Avoid short noise
        if len(entity_name) > 4:
            companies_found.add(entity_name)
            
    return list(companies_found)

def analyze_sentiment(text):
    """
    Lightweight sentiment analysis based on keyword counting.
    Returns 'Positive', 'Negative', or 'Neutral'.
    """
    if not text or not isinstance(text, str):
        return 'Neutral'
        
    text_lower = text.lower()
    # Simple word tokenizer
    words = re.findall(r'\b[a-z]{3,}\b', text_lower)
    
    pos_score = sum(1 for w in words if w in POSITIVE_WORDS)
    neg_score = sum(1 for w in words if w in NEGATIVE_WORDS)
    
    if pos_score > neg_score:
        return 'Positive'
    elif neg_score > pos_score:
        return 'Negative'
    else:
        return 'Neutral'

def extract_trending_keywords(df, num_keywords=20):
    """
    Tokenizes titles and contents, filters stop words, and returns a dataframe
    of the top N keywords with their frequencies.
    """
    if df.empty:
        return []
        
    text_corpus = []
    for _, row in df.iterrows():
        title = str(row.get('title', ''))
        content = str(row.get('content', ''))
        text_corpus.append(title)
        # Weight titles more by adding them twice
        text_corpus.append(title)
        # Take first 500 chars of content for speed
        text_corpus.append(content[:500])
        
    full_text = " ".join(text_corpus).lower()
    # Find all alphabetical words
    words = re.findall(r'\b[a-z]{3,15}\b', full_text)
    
    filtered_words = [w for w in words if w not in STOP_WORDS]
    counts = Counter(filtered_words)
    
    return counts.most_common(num_keywords)
