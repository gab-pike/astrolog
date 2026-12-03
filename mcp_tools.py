
import os
from typing import Any

import httpx


ASTROLOG_API_URL = os.environ.get(
    "ASTROLOG_API_URL",
    "http://10.10.10.156:5010"
).rstrip("/")


def fetch_api(
    endpoint: str,
    expected_type: type = dict
) -> Any:
    """Retrieve JSON from the existing Astrolog API."""
    try:
        response = httpx.get(
            f"{ASTROLOG_API_URL}{endpoint}",
            timeout=10.0
        )
        response.raise_for_status()

        data = response.json()

        if not isinstance(data, expected_type):
            raise ValueError("Unexpected API response format.")

        return data

    except httpx.HTTPStatusError as exc:
        raise RuntimeError(
            f"Astrolog API returned HTTP "
            f"{exc.response.status_code}."
        ) from exc

    except httpx.RequestError as exc:
        raise RuntimeError(
            "Unable to connect to the Astrolog API."
        ) from exc

    except ValueError as exc:
        raise RuntimeError(
            "Astrolog returned an invalid JSON response."
        ) from exc


def get_current_sky() -> dict[str, Any]:
    """
    Retrieve the complete current astrology snapshot.

    Includes planetary positions, zodiac signs, degrees,
    retrogrades, aspects, houses, Ascendant, Midheaven,
    moon phase, and the calculation timestamp.

    Use for collective astrology forecasts or detailed
    analysis of current celestial influences.
    """
    return fetch_api("/api/now")


def get_planet_position(planet: str) -> dict[str, Any]:
    """
    Retrieve the current position of a specific planet
    or astrological point.

    Supported names include Sun, Moon, Mercury, Venus,
    Mars, Jupiter, Saturn, Uranus, Neptune, Pluto,
    North Node, and Lilith.

    Returns sign, degree, longitude, retrograde status,
    and calculation timestamp.
    """
    sky = fetch_api("/api/now")
    positions = sky["positions"]

    for name, position in positions.items():
        if name.casefold() == planet.strip().casefold():
            return {
                "planet": name,
                **position,
                "timestamp_utc": sky["timestamp_utc"]
            }

    raise ValueError(
        f"Unknown astrological point: {planet}. "
        f"Available points: {', '.join(positions)}"
    )


def get_moon_info() -> dict[str, Any]:
    """
    Retrieve the current lunar phase, illumination,
    waxing or waning status, zodiac sign, and degree.

    Use for questions about the current moon,
    lunar cycles, or moon-related astrology.
    """
    sky = fetch_api("/api/now")

    return {
        "phase": sky["moon"]["phase"],
        "illumination_pct": sky["moon"]["illumination_pct"],
        "waxing": sky["moon"]["waxing"],
        "elongation": sky["moon"]["elongation"],
        "position": sky["positions"]["Moon"],
        "timestamp_utc": sky["timestamp_utc"]
    }


def get_retrogrades() -> dict[str, Any]:
    """
    Retrieve all currently retrograde planets and
    astrological points.

    Use for questions about Mercury retrograde or
    any other current planetary retrograde.
    """
    sky = fetch_api("/api/now")

    retrogrades = {
        name: position
        for name, position in sky["positions"].items()
        if position.get("retrograde") is True
    }

    return {
        "retrogrades": retrogrades,
        "count": len(retrogrades),
        "mercury_retrograde": (
            sky["positions"]["Mercury"]["retrograde"]
        ),
        "timestamp_utc": sky["timestamp_utc"]
    }


def get_current_aspects(
    max_orb: float = 3.0
) -> dict[str, Any]:
    """
    Retrieve current astrological aspects sorted
    from tightest to widest orb.

    max_orb is the maximum allowed orb in degrees.
    Defaults to 3 degrees for stronger aspects.
    Increase it to include wider aspects.

    Use for interpreting current planetary interactions.
    """
    if not 0 <= max_orb <= 180:
        raise ValueError(
            "max_orb must be between 0 and 180 degrees."
        )

    sky = fetch_api("/api/now")

    aspects = sorted(
        (
            aspect for aspect in sky["aspects"]
            if aspect["orb"] <= max_orb
        ),
        key=lambda aspect: aspect["orb"]
    )

    return {
        "max_orb_degrees": max_orb,
        "count": len(aspects),
        "aspects": aspects,
        "timestamp_utc": sky["timestamp_utc"]
    }



# --- Saved chart library ---

from urllib.parse import quote


def list_saved_charts() -> dict[str, Any]:
    """
    List all available saved natal charts in Astrolog.

    Use this tool to discover which people have saved
    charts and identify their exact chart names before
    requesting natal charts or personal transits.

    Returns chart names only, excluding raw birth details.
    """
    charts = fetch_api(
        "/api/charts",
        expected_type=list
    )

    names = sorted(
        (chart["name"] for chart in charts),
        key=str.casefold
    )

    return {
        "count": len(names),
        "charts": names
    }


def _resolve_chart_name(name: str) -> str:
    """Resolve a chart name without guessing identity."""

    names = list_saved_charts()["charts"]
    requested = name.strip()

    if not requested:
        raise ValueError("A chart name is required.")

    # Prefer an exact match.
    if requested in names:
        return requested

    # Otherwise allow case-insensitive matching.
    matches = [
        saved_name
        for saved_name in names
        if saved_name.casefold() == requested.casefold()
    ]

    if len(matches) == 1:
        return matches[0]

    if len(matches) > 1:
        raise ValueError(
            "Multiple matching charts exist. "
            "Please specify the exact chart name."
        )

    raise ValueError(
        f"No saved chart found for '{requested}'. "
        "Use list_saved_charts to find available names."
    )


def get_natal_chart(name: str) -> dict[str, Any]:
    """
    Retrieve a saved natal chart by the person's name.

    Includes natal planetary positions, zodiac signs,
    degrees, house cusps, Ascendant, Midheaven,
    natal aspects, and birth moon phase.

    Use list_saved_charts if the exact name is unknown.

    This tool can be called multiple times with different
    names to interpret or compare multiple people's charts.

    Raw birth details are intentionally excluded.
    """
    chart_name = _resolve_chart_name(name)
    encoded_name = quote(chart_name, safe="")

    data = fetch_api(
        f"/api/charts/{encoded_name}"
    )

    chart = data["chart"]

    return {
        "chart_name": chart_name,
        "positions": chart["positions"],
        "houses": chart["houses"],
        "aspects": chart["aspects"],
        "moon": chart["moon"]
    }


def get_personal_transits(
    name: str,
    max_orb: float = 3.0
) -> dict[str, Any]:
    """
    Retrieve current planetary transits affecting
    a specific saved natal chart.

    The name parameter identifies the saved chart.

    Returns current planetary placements, lunar data,
    and aspects between transiting and natal planets.

    In each transit aspect, 'a' is the transiting body
    and 'b' is the natal body.

    max_orb specifies the maximum orb in degrees.
    Defaults to 3 degrees.

    Call separately for each person when comparing
    how current astrology affects multiple people.
    """
    if not 0 <= max_orb <= 180:
        raise ValueError(
            "max_orb must be between 0 and 180 degrees."
        )

    chart_name = _resolve_chart_name(name)
    encoded_name = quote(chart_name, safe="")

    data = fetch_api(
        f"/api/transits/{encoded_name}"
    )

    transit_aspects = sorted(
        (
            aspect
            for aspect in data["transit_aspects"]
            if aspect["orb"] <= max_orb
        ),
        key=lambda aspect: aspect["orb"]
    )

    return {
        "chart_name": chart_name,
        "timestamp_utc": data["timestamp_utc"],
        "current_positions": data["positions"],
        "moon": data["moon"],
        "max_orb_degrees": max_orb,
        "transit_count": len(transit_aspects),
        "transit_aspects": transit_aspects
    }
