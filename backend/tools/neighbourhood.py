import httpx
from langchain_core.tools import tool

HEADERS = {"User-Agent": "KampalaHomesAssistant/1.0 (Turing College student project)"}
NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
OVERPASS_URLS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
]

AMENITY_LABELS = {
    "school": "Schools",
    "hospital": "Hospitals",
    "clinic": "Clinics",
    "pharmacy": "Pharmacies",
    "bank": "Banks",
    "fuel": "Fuel stations",
    "marketplace": "Markets",
    "supermarket": "Supermarkets",
}


def geocode(area: str):
    """Turn an area name into (lat, lon), or None if it can't be found."""
    response = httpx.get(
        NOMINATIM_URL,
        params={"q": f"{area}, Uganda", "format": "json", "limit": 1},
        headers=HEADERS,
        timeout=10,
    )
    response.raise_for_status()
    places = response.json()
    if not places:
        return None
    return float(places[0]["lat"]), float(places[0]["lon"])


def fetch_amenities(lat: float, lon: float, radius_m: int) -> list:
    """Ask OpenStreetMap (Overpass API) for amenities, trying a backup server if needed."""
    query = f"""
    [out:json][timeout:20];
    (
      nwr["amenity"~"^(school|hospital|clinic|pharmacy|bank|fuel|marketplace)$"](around:{radius_m},{lat},{lon});
      nwr["shop"="supermarket"](around:{radius_m},{lat},{lon});
    );
    out tags;
    """
    last_error = None
    for url in OVERPASS_URLS:
        try:
            response = httpx.post(url, data={"data": query}, headers=HEADERS, timeout=20)
            response.raise_for_status()
            return response.json().get("elements", [])
        except httpx.HTTPError as error:  # includes timeouts
            last_error = error
    raise last_error

def summarise(elements: list, area: str, radius_m: int) -> str:
    """Count places per category and keep up to 3 example names each."""
    counts, examples = {}, {}
    for element in elements:
        tags = element.get("tags", {})
        label = AMENITY_LABELS.get(tags.get("amenity") or tags.get("shop"))
        if not label:
            continue
        counts[label] = counts.get(label, 0) + 1
        name = tags.get("name")
        if name and len(examples.setdefault(label, [])) < 3:
            examples[label].append(name)

    if not counts:
        return f"No mapped amenities found within {radius_m} m of {area}. Map data may be incomplete."

    lines = [f"Within {radius_m} m of {area} (OpenStreetMap data):"]
    for label, count in sorted(counts.items(), key=lambda item: -item[1]):
        names = ", ".join(examples.get(label, []))
        lines.append(f"- {label}: {count}" + (f" (e.g. {names})" if names else ""))
    lines.append("Note: OpenStreetMap is community-maintained, so some places may be missing.")
    return "\n".join(lines)


@tool
def get_neighbourhood_info(area: str, radius_m: int = 1500) -> str:
    """Look up real places near a neighbourhood using live OpenStreetMap data:
    schools, hospitals, clinics, pharmacies, banks, fuel stations, markets
    and supermarkets.

    Use this when the user asks what an area is like, what is nearby, or
    whether an area suits families, students or commuters.
    - area: neighbourhood name, e.g. "Ntinda" or "Kira"
    - radius_m: search radius in metres (default 1500, maximum 3000)
    """
    radius_m = max(300, min(radius_m, 3000))  # keep requests reasonable
    try:
        coords = geocode(area)
        if coords is None:
            return f"Could not find '{area}' on the map. Ask the user to check the spelling."
        elements = fetch_amenities(*coords, radius_m)
    except httpx.TimeoutException:
        return "The map service took too long to respond. Tell the user to try again shortly."
    except (httpx.HTTPError, ValueError, KeyError) as error:
        return f"Could not get map data ({type(error).__name__}). Answer without neighbourhood data."
    return summarise(elements, area, radius_m)