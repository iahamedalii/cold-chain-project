"""
Scripted, physically-reasonable failure events layered on top of baseline
sensor readings — NOT random per-reading noise. Each function takes a
baseline reading dict and returns a modified copy.
"""

# Gradual cooling-unit failure: a degrading compressor raises temperature
# in stages rather than jumping instantly, matching the brief's
# 4C -> 8C -> 12C -> 15C profile (with intermediate steps for smoother
# streaming behavior).
COOLING_FAILURE_PROFILE_C = [4.0, 6.0, 8.0, 10.0, 12.0, 13.5, 15.0]


def apply_cooling_failure(reading, step_index):
    """step_index: 0-based position within the failure event. Once past
    the profile's length, holds at the worst value — a stalled compressor
    doesn't recover on its own without manual intervention."""
    idx = min(step_index, len(COOLING_FAILURE_PROFILE_C) - 1)
    reading = dict(reading)
    reading["temperature_c"] = COOLING_FAILURE_PROFILE_C[idx]
    # Humidity control degrades alongside a failing cooling unit as warm,
    # dry ambient air displaces the cold, moist air inside.
    reading["humidity_pct"] = max(30.0, reading.get("humidity_pct", 55.0) - step_index * 2.0)
    return reading


def apply_environmental_spike(reading):
    """A brief external event (e.g. a delivery-stop door opening) lets in
    warm air and light for one reading before the unit reseals."""
    reading = dict(reading)
    reading["temperature_c"] = reading.get("temperature_c", 4.0) + 6.0
    reading["light_lux"] = reading.get("light_lux", 20.0) + 500.0
    reading["humidity_pct"] = max(20.0, reading.get("humidity_pct", 55.0) - 15.0)
    return reading
