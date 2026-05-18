# Google Maps Contact Web Crawler (Lead Enrichment Automation)

A Python automation project that scrapes business listings from Google Maps and crawls business websites to extract **validated public contact information** (email, phone number, and social media links).

This project is useful for **lead generation**, business research, and contact validation workflows.

---

## 🚀 Features
- Scrape Google Maps business listings (name, rating, address, category, website URL)
- Automatically crawl extracted websites using Playwright
- Extract public contact information:
  - Email addresses
  - Phone numbers
  - Instagram / Facebook / WhatsApp links
- Basic validation and filtering
- Deduplication to prevent duplicate leads
- Export structured dataset into CSV/Excel-ready format

---

## 🛠 Tech Stack
- Python
- Playwright
- Regex-based extraction
- CSV / Excel export

---

## 📌 Workflow
1. Scrape business listings from Google Maps  
2. Collect website URLs from each listing  
3. Crawl each website automatically  
4. Extract public contact info from the website  
5. Validate + deduplicate results  
6. Export clean structured dataset  

---

## 📂 Output Example
The crawler generates a dataset like:

| business_name | website | email | phone | instagram | facebook |
|-------------|---------|-------|-------|-----------|----------|

---

## ⚙️ Installation
```bash
git clone https://github.com/AqilaFadia/google-maps-contact-web-crawler.git
cd google-maps-contact-web-crawler
pip install -r requirements.txt
playwright install
