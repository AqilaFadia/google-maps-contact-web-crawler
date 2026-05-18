import re
import os
import csv
from datetime import datetime
from playwright.sync_api import sync_playwright
from maps_scraper import scrape_places, search_google_maps
from utils.cleaning_utils import (
    clean_text,
    clean_phone,
    clean_address
)

def save_results(results, filename):
    """
    Exports scraped data into an Excel (.xlsx) file with automated data cleaning.
    """
    # Ensure the output directory exists
    os.makedirs("data", exist_ok=True)

    # Generate a unique timestamp for the filename to prevent overwriting
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    xlsx_path = f"data/{filename}_{ts}.xlsx"

    # Initialize Excel workbook and active sheet
    from openpyxl import Workbook
    wb = Workbook()
    ws = wb.active
    ws.title = "Results"

    # Extract headers from the keys of the first data dictionary
    headers = results[0].keys()
    ws.append(list(headers))

    # Iterate through results to clean and append data to the sheet
    for row in results:
        cleaned = []
        for h in headers:
            v = row.get(h, "")

            # Apply specific cleaning logic based on the column type
            if h in ["phone", "phone_website"]:
                v = clean_phone(v)

            if h == "address":
                v = clean_address(v)

            v = clean_text(v)
            cleaned.append(v)

        ws.append(cleaned)

    # Save the final spreadsheet
    wb.save(xlsx_path)
    print(f"[SAVED] {xlsx_path}")
    

def save_results_csv(results, filename):
    """
    Exports scraped data into a standard CSV format.
    """
    os.makedirs("data", exist_ok=True)

    # Generate unique filename with timestamp
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    csv_path = f"data/{filename}_{ts}.csv"

    # Error handling for empty result sets
    if not results:
        print("[WARN] No data to save")
        return

    headers = results[0].keys()

    # Open file with UTF-8 encoding to support various characters
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        for row in results:
            writer.writerow(row)

    print(f"[SAVED] {csv_path}")
    

def normalize_value(value):
    """
    Converts complex data types (lists/dicts) into strings for flat file storage.
    """
    if value is None:
        return ""
    if isinstance(value, list):
        return ", ".join(
            str(v) if not isinstance(v, dict) else str(v)
            for v in value
        )
    if isinstance(value, dict):
        return str(value)
    return value


def clean_result(row: dict) -> dict:
    """
    Batch cleans a single result record using utility functions.
    """
    return {
        "name": clean_text(row.get("name")),
        "address": clean_address(row.get("address")),
        "phone": clean_phone(row.get("phone")),
        "email": clean_text(row.get("email")),
        "website": clean_text(row.get("website"))
    }
    

def query_to_filename(query: str) -> str:
    """
    Sanitizes search queries to be used as valid, filesystem-friendly filenames.
    """
    query = query.lower().strip()
    query = re.sub(r"[^\w\s-]", "", query) # Remove special characters
    query = re.sub(r"\s+", "_", query)    # Replace spaces with underscores
    return query

    
def main():
    """
    Entry point for the Google Maps Scraper automation.
    """
    # Configuration: Define the target niche and location
    QUERY = "cafe in sidney"
    filename = query_to_filename(QUERY)

    # Initialize Playwright Browser Automation
    with sync_playwright() as p:
        # Launch Chromium browser (Headless=False allows visual monitoring)
        browser = p.chromium.launch(headless=False, slow_mo=40)
        page = browser.new_page()

        # Step 1: Execute search on Google Maps
        search_google_maps(page, QUERY)

        # Step 2: Extract data from results (Scraping phase)
        raw_results = scrape_places(page, browser, max_results=10)

        # Step 3: Data Sanitization Loop
        results = []
        for r in raw_results:
            r["phone_maps"] = clean_phone(r.get("phone_maps"))
            r["phone_website"] = clean_phone(r.get("phone_website"))
            r["address"] = clean_address(r.get("address"))
            results.append(r)

        # Step 4: Multi-format Data Persistence
        save_results(results, filename)     # Save as Excel
        save_results_csv(results, filename) # Save as CSV
 
        browser.close()
        
if __name__ == "__main__":
    main()