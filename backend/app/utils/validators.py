def require_fields(payload, fields):
    """Returns a list of missing field names from a JSON payload dict.
    Empty list = nothing missing."""
    if payload is None:
        return list(fields)
    return [f for f in fields if f not in payload or payload[f] is None]
