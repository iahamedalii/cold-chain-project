from datetime import datetime


def parse_timestamp(value):
    """Parses an ISO timestamp string, tolerating a trailing 'Z' (which
    Python's datetime.fromisoformat only accepts natively from 3.11+).
    Falls back to now() if no value is given."""
    if not value:
        return datetime.utcnow()
    return datetime.fromisoformat(value.replace("Z", "+00:00"))
