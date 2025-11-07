from datetime import datetime
from dateutil import parser

def normalize_date(date_str: str):
    """
    Try to parse messy date strings into a proper datetime object.
    Cassandra requires a valid timestamp or None.
    """
    if not date_str or not isinstance(date_str, str):
        return None

    # Common fixes
    date_str = date_str.strip()
    if len(date_str) == 4 and date_str.isdigit():
        # Only year given → default to Jan 1 of that year
        return datetime(int(date_str), 1, 1)
    
    # Replace abbreviated months if needed (Cassandra expects numeric format)
    try:
        return parser.parse(date_str, fuzzy=True)
    except Exception:
        try:
            # Try adding missing day/month defaults
            parts = date_str.split("-")
            if len(parts) == 2:  # e.g. 2013-03
                return datetime(int(parts[0]), int(parts[1]), 1)
        except Exception:
            pass
    return None


def normalize_record(record: dict) -> dict:
    """
    Normalize a fetched record before inserting into Cassandra.
    Fixes date format and ensures list fields are lists.
    """
    normalized = record.copy()

    # Fix published_at
    normalized["published_at"] = normalize_date(record.get("published_at"))

    # Ensure organizations is always a list
    orgs = record.get("organizations")
    if orgs and not isinstance(orgs, list):
        normalized["organizations"] = [orgs]
    elif not orgs:
        normalized["organizations"] = []

    # Optional cleaning (empty strings → None)
    for key, val in normalized.items():
        if isinstance(val, str) and val.strip() == "":
            normalized[key] = None

    return normalized
