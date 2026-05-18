import re

# Standard Regular Expression for validating email formats
EMAIL_REGEX = r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"

# List of file extensions to ignore to prevent false positives (e.g., image filenames)
INVALID_KEYWORDS = (
    ".png", ".jpg", ".jpeg", ".svg", ".webp",
    ".css", ".js", ".gif", ".ico"
)


def _clean(email: str) -> str:
    """
    Sanitizes extracted email strings by removing protocols, 
    query parameters, and unwanted whitespaces.
    """
    email = email.lower().strip()
    email = email.replace("mailto:", "")
    # Remove URL parameters (e.g., 'info@site.com?subject=hello' -> 'info@site.com')
    email = email.split("?")[0]  
    email = email.replace(" ", "")
    return email


def _is_valid(email: str) -> bool:
    """
    Performs secondary validation to ensure the string is a genuine email address
    and not a false positive from a file path or script.
    """
    if "@" not in email:
        return False

    local, _, domain = email.partition("@")

    # Filter out assets that might contain an '@' but aren't emails (e.g., image@2x.png)
    for bad in INVALID_KEYWORDS:
        if bad in local:
            return False

    # Ensure the domain has a suffix (e.g., .com, .id)
    if "." not in domain:
        return False

    return True


def extract_emails(text: str = "", html: str = "") -> list:
    """
    A multi-layer extraction function that scans visible text, 
    HTML href attributes, and custom data attributes for email addresses.
    """
    emails = set() # Use a set to automatically handle deduplication

   
    # VISIBLE TEXT SCANNING
    if text:
        for e in re.findall(EMAIL_REGEX, text):
            e = _clean(e)
            if _is_valid(e):
                emails.add(e)
                

    # MAILTO PROTOCOL EXTRACTION
    if html:
        # Specifically targets emails within <a href="mailto:..."> tags
        mailtos = re.findall(
            r'mailto:([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})',
            html,
            re.I
        )
        for m in mailtos:
            e = _clean(m)
            if _is_valid(e):
                emails.add(e)
                
    # 3. METADATA & ATTRIBUTE EXTRACTION
    # Scans 'data-email' tags or 'aria-labels' where emails are often stored 
    # to hide them from simple bots or for accessibility.
    attr_patterns = [
        r'data-email=["\']([^"\']+)["\']',
        r'aria-label=["\'][^"\']*?([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})["\']'
    ]

    for p in attr_patterns:
        for m in re.findall(p, html, re.I):
            e = _clean(m)
            if _is_valid(e):
                emails.add(e)

    return list(emails)