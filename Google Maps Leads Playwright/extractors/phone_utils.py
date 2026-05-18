import phonenumbers

def extract_phones(text):
    """
    Parses raw text to identify and extract valid phone numbers.
    It standardizes found numbers into the international E.164 format.
    """
    phones = []

    # Iterate through the text using Google's PhoneNumberMatcher to find digit patterns
    for match in phonenumbers.PhoneNumberMatcher(text, None):
        number = match.number

        # Validation Check: Ensure the number is a plausible/real phone number
        if not phonenumbers.is_valid_number(number):
            continue

        # Standardization: Convert number to E.164 format (e.g., +62812345678)
        phone_e164 = phonenumbers.format_number(
            number, phonenumbers.PhoneNumberFormat.E164
        )

        phones.append((phone_e164))

    # Return a list of unique numbers only (deduplicated via set)
    return list(set(phones))


def extract_first_phone(text):
    """
    Convenience helper to extract the primary phone number from a block of text.
    Useful for lead generation where only one contact point is needed.
    """
    phones = extract_phones(text)
    return phones[0] if phones else None