import time
import random
import requests
from config import USER_AGENTS, REQUEST_TIMEOUT, MAX_RETRIES, DEFAULT_DELAY
from utils.logger import setup_logger

logger = setup_logger("helpers")

def get_headers():
    """
    Returns HTTP headers with a randomly rotated User-Agent to mitigate simple blocks.
    """
    return {
        "User-Agent": random.choice(USER_AGENTS),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
        "Accept-Encoding": "gzip, deflate, br",
        "Connection": "keep-alive"
    }

def safe_request(url, method="GET", data=None, params=None, delay=DEFAULT_DELAY):
    """
    Performs a safe HTTP request with retries, exponential backoff, and a rate-limiting delay.
    """
    if delay > 0:
        time.sleep(delay)
        
    headers = get_headers()
    
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            logger.info(f"HTTP {method} to {url} (Attempt {attempt}/{MAX_RETRIES})")
            if method.upper() == "GET":
                response = requests.get(url, headers=headers, params=params, timeout=REQUEST_TIMEOUT)
            else:
                response = requests.post(url, headers=headers, data=data, timeout=REQUEST_TIMEOUT)
                
            if response.status_code == 200:
                return response
            elif response.status_code in [403, 429]:
                logger.warning(f"Access denied/Rate limited (Status {response.status_code}) for URL: {url}")
                # Back off longer if rate limited
                time.sleep(2.0 ** attempt)
            else:
                logger.warning(f"HTTP Status {response.status_code} for URL: {url}")
                time.sleep(1.0)
        except requests.exceptions.RequestException as e:
            logger.error(f"Request exception for URL {url} on attempt {attempt}: {e}")
            time.sleep(2.0 ** attempt)
            
    return None
