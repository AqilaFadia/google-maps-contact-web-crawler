from urllib.parse import urljoin, urlparse

# Keywords used to identify potential contact/about pages within a website
CONTACT_KEYWORDS = [
    "contact", "kontak", "hubungi", "about", "tentang",
    "support", "help", "cs", "customer",
    "service", "layanan", "bantuan",
    "reach", "touch", "office", "lokasi", "about-us", "contact-us", "#",
    "mailto"
]

def detect_contact_links(page, base_url):
    """
    Parses all anchor tags on a page to identify links that likely contain contact info.
    Uses domain validation to ensure the crawler stays within the target website.
    """
    links = set()

    # Locate all anchor tags that possess an 'href' attribute
    anchors = page.locator("a[href]")
    count = anchors.count()

    for i in range(count):
        try:
            href = anchors.nth(i).get_attribute("href")
            if not href:
                continue

            href_lower = href.lower()

            # Check if the URL contains any of the defined contact keywords
            if any(k in href_lower for k in CONTACT_KEYWORDS):
                # Convert relative URLs (e.g., /contact) to absolute URLs (e.g., https://site.com/contact)
                full_url = urljoin(base_url, href)

                # Security/Scope Check: Ensure the link belongs to the same domain
                # This prevents the scraper from accidentally jumping to external social media sites
                if urlparse(full_url).netloc == urlparse(base_url).netloc:
                    links.add(full_url)

        except Exception:
            # Silently skip elements that become detached or unreadable during parsing
            continue

    return list(links)