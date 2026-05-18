import re

def clean_phone(phone):
    """
    Standardizes phone numbers by removing all non-numeric characters 
    except for the plus (+) sign.
    Example: "(+62) 812-345" -> "+62812345"
    """
    if not phone:
        return ""
    # Use Regex to keep only digits and the plus symbol
    return re.sub(r"[^\d+]", "", phone)


def clean_address(address: str) -> str:
    """
    Cleans raw address strings by removing non-ASCII characters (Maps glyphs),
    special symbols, and redundant whitespaces.
    """
    if not address:
        return ""

    # Remove non-ASCII characters (like Google Maps icons/glyphs)
    # [^\x00-\x7F] matches any character outside the standard ASCII range
    address = re.sub(r"[^\x00-\x7F]+", " ", address)

    # Normalize whitespace: replaces multiple spaces/tabs/newlines with a single space
    address = re.sub(r"\s+", " ", address)

    return address.strip()


def clean_text(value):
    """
    Basic string sanitization to ensure data consistency 
    and remove leading/trailing whitespace.
    """
    if value is None:
        return ""
    return str(value).strip()