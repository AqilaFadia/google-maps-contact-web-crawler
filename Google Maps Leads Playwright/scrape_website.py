from extractors.phone_utils import extract_phones
from extractors.email_utils import extract_emails
from utils.contact_detector import detect_contact_links


def auto_scroll(page, max_scroll=4):
    """
    Simulates human-like scrolling to trigger lazy-loaded content.
    This ensures that contact info hidden in footers is loaded into the DOM.
    """
    for _ in range(max_scroll):
        try:
            page.mouse.wheel(0, 1200)
            page.wait_for_timeout(1200) # Wait for content to render
        except:  # noqa: E722
            break


def scrape_website_contact(browser, base_url):
    """
    Orchestrates a two-stage crawling process to find contact information:
    1. Scan the Homepage.
    2. Scan sub-pages (Contact, About, etc.) if info is missing on the homepage.
    """
    result = {"email": None, "phone_website": None}

    if not base_url:
        return result

    # Open a new tab for each website to keep memory usage efficient
    page = browser.new_page()
    page.set_default_timeout(15000) # Prevents the script from hanging on slow websites

    try:
       
        # STAGE 1: ANALYSIS OF THE HOMEPAGE
        try:
            # Use 'domcontentloaded' for faster execution instead of waiting for all images
            page.goto(base_url, wait_until="domcontentloaded")
        except Exception as e:
            print(f"[ERROR] Could not visit {base_url}: {e}")
            return result

        auto_scroll(page)
        page.wait_for_timeout(1000)

        # Extract both raw HTML and visible text for thorough regex scanning
        html = page.content()
        text = page.locator("body").inner_text()

        # Execute extraction logic using utility modules
        emails = extract_emails(text, html)
        phones = extract_phones(text)

        if emails:
            result["email"] = emails[0]
        if phones:
            result["phone_website"] = phones[0]

        # Optimization: If both are found, skip further crawling to save time
        if result["email"] or result["phone_website"]:
            return result


        # STAGE 2: TARGETED SUB-PAGE CRAWLING (CONTACT PAGES)
        # Logic to find links like 'contact-us', 'about', 'get-in-touch', etc.
        contact_links = detect_contact_links(page, base_url)

        for link in contact_links:
            try:
                page.goto(link, wait_until="domcontentloaded")
                auto_scroll(page)

                html = page.content()
                text = page.locator("body").inner_text()

                # Search for emails and phones in sub-page
                emails = extract_emails(text, html)
                phones = extract_phones(text)

                # Only update if data was not previously found on the homepage
                if emails and not result["email"]:
                    result["email"] = emails[0]
                if phones and not result["phone_website"]:
                    result["phone_website"] = phones[0]

                # Stop crawling once we have successfully found contact details
                if result["email"] or result["phone_website"]:
                    break

            except:  # noqa: E722
                continue # If one contact link fails, move to the next one

    finally:
        # Ensure the page (tab) is closed even if an error occurs to prevent memory leaks
        page.close()

    return result