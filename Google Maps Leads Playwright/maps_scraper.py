from scrape_website import scrape_website_contact
from utils.cleaning_utils import clean_address


# SEARCH ENGINE AUTOMATION
def search_google_maps(page, query: str):
    """
    Navigates to Google Maps and performs a search for a specific query.
    """
    # Navigate to the Google Maps URL
    page.goto(
        "https://www.google.com/maps",
        timeout=90000,
        wait_until="domcontentloaded"
    )

    # Wait for the search input to be ready using a stable attribute selector
    page.wait_for_selector('input[name="q"]', timeout=60000)

    # Locate the search input, clear it, and type the query with a human-like delay
    search_input = page.locator('input[name="q"]')
    search_input.click()
    search_input.fill("")
    search_input.type(query, delay=60)

    # Trigger the search by clicking the search button
    page.locator("button.mL3xi").click()
    
    # Wait for the results to load
    page.wait_for_timeout(8000)

    print(f"[OK] Google Maps search: {query}")


# DATA EXTRACTION HELPERS
def get_text_safe(page, selector):
    """
    Safely attempts to extract text from a locator without crashing if not found.
    """
    try:
        el = page.locator(selector)
        if el.count() > 0:
            return el.first.inner_text().strip()
    except Exception:
        pass
    return None


def make_unique_key(data):
    """
    Generates a unique identifier for each place to prevent duplicate entries.
    """
    name = (data.get("name") or "").lower().strip()
    address = (data.get("address") or "").lower().strip()
    return f"{name}|{address}"


def get_phone_from_maps(page):
    """
    Extracts the phone number specifically from the Google Maps sidebar attributes.
    """
    try:
        # Target buttons that contain telephone URI patterns
        btn = page.locator('button[data-item-id^="phone:tel:"]')
        if btn.count() > 0:
            raw = btn.first.get_attribute("data-item-id")
            if raw:
                return raw.replace("phone:tel:", "").strip()
    except Exception:
        pass
    return None


# CORE SCRAPING LOGIC
def scrape_places(page, browser, max_results=None):
    """
    Main loop to scroll through the search results and extract detailed information.
    
    Args:
        page: The Playwright page object.
        browser: The browser instance (used for sub-scraping websites).
        max_results: Limit of results to collect (None for all).
    """
    results = []
    seen = set() # Track unique keys to avoid duplicates during infinite scroll

    processed_index = 0
    last_card_count = 0
    idle_scroll = 0
    MAX_IDLE_SCROLL = 10 # Stop if no new items appear after 10 scroll attempts

    while True:
        # Locate all business cards in the sidebar
        cards = page.locator('div[role="article"]')
        card_count = cards.count()

        print(f"[INFO] cards={card_count}, processed={processed_index}")

        # Detection logic for the end of the list
        if card_count == last_card_count:
            idle_scroll += 1
        else:
            idle_scroll = 0

        last_card_count = card_count

        if idle_scroll >= MAX_IDLE_SCROLL:
            print("[STOP] No new results found.")
            break

        # Process new cards starting from the last processed index
        for i in range(processed_index, card_count):

            # Check if user-defined limit is reached
            if max_results is not None and len(results) >= max_results:
                print("[STOP] max_results reached.")
                return results

            card = cards.nth(i)

            try:
                # Click the card to open the detail sidebar
                card.click()
                # Wait for the title element of the detail sidebar to appear
                page.wait_for_selector("h1.DUwDvf", timeout=8000)
                page.wait_for_timeout(1200) # Small delay for dynamic data loading
            except Exception:
                processed_index += 1
                continue

            # Mapping raw data into a structured dictionary
            data = {
                "name": get_text_safe(page, "h1.DUwDvf"),
                "address": clean_address(
                    get_text_safe(page, 'button[data-item-id="address"]')
                ),
                "phone_maps": get_phone_from_maps(page),
                "website": None,
                "email": None,
                "phone_website": None,
                "maps_link": page.url,
            }

            # Check for a website URL in the sidebar
            website_el = page.locator('a[data-item-id="authority"]')
            if website_el.count() > 0:
                data["website"] = website_el.first.get_attribute("href")

            # Check for duplication
            key = make_unique_key(data)
            processed_index += 1

            if key in seen:
                continue
            seen.add(key)

            # Deep Scraping: If a website exists, crawl it for contact info
            if data["website"]:
                contact = scrape_website_contact(browser, data["website"])
                data["email"] = contact.get("email")
                data["phone_website"] = contact.get("phone_website")

            results.append(data)
            print(f"[OK] {len(results)} - {data['name']}")

        # Sidebar Scroll Logic: Trigger infinite loading
        feed = page.locator('div[role="feed"]').first
        for _ in range(2):
            # Execute JavaScript to scroll the specific sidebar div
            feed.evaluate("el => el.scrollBy(0, 1500)")
            page.wait_for_timeout(1200)

    print(f"[DONE] Total scraped: {len(results)}")
    return results