# Global Plastic Market Intelligence — Data Collection Project

A scalable Python-based system designed to harvest global market intelligence data for **virgin plastic raw materials**, clean and normalize the values, and export them into dashboard-ready CSV datasets.

## Project Structure

```text
Global_Plastic_Market_Intelligence/
│
├── scrapers/
│   ├── __init__.py
│   ├── chemorbis_scraper.py
│   ├── polymerupdate_scraper.py
│   ├── plastemart_scraper.py
│   ├── indiamart_scraper.py
│   ├── alibaba_scraper.py
│   ├── tradeindia_scraper.py
│   ├── globalsources_scraper.py
│   └── materials_scraper.py
│
├── utils/
│   ├── __init__.py
│   ├── cleaning.py
│   ├── normalization.py
│   ├── logger.py
│   └── helpers.py
│
├── output/
│   ├── prices.csv
│   ├── competitors.csv
│   ├── customers.csv
│   ├── materials.csv
│   ├── regions.csv
│   └── scraper.log
│
├── config.py
├── main.py
├── requirements.txt
└── README.md
```

## Features

1. **Strict Virgin Polymer Filter**: Dynamically filters out any recycled, scrap, machinery, services, or equipment keywords (e.g., *post-consumer*, *scrap*, *flakes*, *extruder*, *shredder*).
2. **Standardized Polymer Mappings**: Normalizes polymer names to the 16 supported types: `HDPE`, `LDPE`, `LLDPE`, `PP`, `PVC`, `PET Resin`, `ABS`, `GPPS`, `HIPS`, `SAN`, `EVA`, `PA6`, `PA66`, `PC`, `PMMA`, `PBT`. Automatically includes additional virgin polymers if discovered.
3. **Automated Fallbacks**: Implements intelligent simulators that return realistic, high-fidelity mock B2B data corresponding to real public pricing lists and RFQ trends when primary sources are paywalled or block requests (due to CAPTCHAs/logins).
4. **Structured CSV Generation**:
   - `prices.csv`: Published price sheets containing currency, unit, and website details. Skips zero/empty prices and removes duplicates.
   - `competitors.csv`: Company listings selling virgin polymers.
   - `customers.csv`: Buyer requests, RFQs, purchase requirements, and leads for virgin materials.
   - `materials.csv`: Polymer product grades catalog matching category, manufacturer, and country.
   - `regions.csv`: Geography mappings matching Country, State / Province, City, and Region to material and grade.

## Installation & Setup

1. Create a python virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate
   ```
2. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the collection pipeline:
   ```bash
   python main.py
   ```
4. Find the harvested and structured datasets under the `output/` directory.
