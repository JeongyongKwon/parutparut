"""Use the parking evaluator itself; never maintain a second rainfall policy."""

import hashlib
import itertools
from pathlib import Path

import evaluate_risk as risk_module
import risk_rules
import validation


def rule_signature():
    # Source fingerprints are independent of Python's AST schema/version and
    # normalize Git's CRLF/LF conversion. Rule source edits require a rebuild.
    return {module.__name__: hashlib.sha256((
                Path(module.__file__).read_text(encoding="utf-8-sig").rstrip() + "\n").encode()).hexdigest()
            for module in (risk_module, risk_rules, validation)}


def view_id(years):
    years = tuple(sorted(set(years)))
    if len(years) > 4 or any(type(y) is not int or y not in risk_rules.YEARS for y in years):
        raise ValueError("A weather view contains at most four supported scenario years")
    return "years_" + "_".join(map(str, years)) if years else "below_threshold"


def scenario_sets():
    return [years for size in range(5)
            for years in itertools.combinations(risk_rules.YEARS, size)]


def checked_maps(years):
    return {kind: sorted({max((y for y in available if y <= scenario), default=0)
                          for scenario in years} - {0})
            for kind, available in risk_rules.MAP_YEARS.items()}


def select_weather(weather):
    """Exactly current + next 3 hours, cumulative forecast, and non-nested maps."""
    if weather is not None and not isinstance(weather, dict):
        raise ValueError("weather must be a dictionary or null")
    parking = dict(near_river=0, facility_type="outdoor_open",
                   **dict.fromkeys(risk_rules.MAP_FIELDS, 0))
    result = risk_module.evaluate_risk(parking, weather)
    missing = result.get("reason_code") == "weather_unavailable"
    years = sorted({row["scenario_years"] for row in result["timeline"]
                    if row["scenario_years"] is not None})
    return {"status": "weather_unavailable" if missing else "ready",
            "view_id": None if missing else view_id(years),
            "scenario_years": years, "maximum_scenario_years": result["scenario_years"],
            "checked_maps": checked_maps(years), "timeline": result["timeline"],
            "window_h": 3, "temporary_thresholds": True,
            "warning_level": (weather or {}).get("warning_level", "unknown"),
            "scope": "flood_map_exclusion_only"}


def policy_metadata():
    return {"years": list(risk_rules.YEARS),
            "hourly_thresholds_mm": list(risk_rules.HOURLY_THRESHOLDS),
            "cumulative_thresholds_mm": list(risk_rules.CUMULATIVE_THRESHOLDS),
            "map_years": {k: list(v) for k, v in risk_rules.MAP_YEARS.items()},
            "window_h": 3, "temporary_thresholds": True,
            "selection": "union of actually checked scenarios, not all lower years or maximum only",
            "signature": rule_signature()}
