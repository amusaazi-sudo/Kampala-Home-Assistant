from typing import Literal, Optional

from langchain_core.tools import tool

from database import get_connection
from tools.formatting import format_listing


def build_search_query(area, listing_type, property_type, min_bedrooms, max_price_ugx):
    """Build a safe, parameterised SQL query from the filters that were given."""
    query = "SELECT * FROM listings WHERE 1=1"
    params = []
    if area:
        areas = [a.strip() for a in area.split(",") if a.strip()][:5]  # max 5 areas
        if areas:
            query += " AND (" + " OR ".join("LOWER(area) LIKE LOWER(?)" for _ in areas) + ")"
            params += [f"%{a}%" for a in areas]
    if listing_type:
        query += " AND listing_type = ?"
        params.append(listing_type)
    if property_type:
        query += " AND property_type = ?"
        params.append(property_type)
    if min_bedrooms is not None:
        query += " AND bedrooms >= ?"
        params.append(min_bedrooms)
    if max_price_ugx is not None:
        query += " AND price_ugx <= ?"
        params.append(max_price_ugx)
    return query + " ORDER BY price_ugx ASC LIMIT 5", params


@tool
def search_properties(
    area: Optional[str] = None,
    listing_type: Optional[Literal["rent", "sale"]] = None,
    property_type: Optional[Literal["apartment", "house", "room", "land"]] = None,
    min_bedrooms: Optional[int] = None,
    max_price_ugx: Optional[int] = None,
) -> str:
    """Search property listings in and around Kampala, Uganda.

    Use this whenever the user is looking for a place to rent or buy.
    All filters are optional; only pass the ones the user mentioned.
    - area: one or more neighbourhoods, comma-separated, e.g. "Ntinda" or "Ntinda, Kira"
    - listing_type: "rent" or "sale"
    - property_type: "apartment", "house", "room" or "land"
    - min_bedrooms: minimum number of bedrooms
    - max_price_ugx: maximum price in Ugandan shillings (monthly rent, or sale price)
    Returns up to 5 matching listings, cheapest first.
    """
    query, params = build_search_query(
        area, listing_type, property_type, min_bedrooms, max_price_ugx
    )
    with get_connection() as conn:
        rows = conn.execute(query, params).fetchall()

    if not rows:
        return "No listings match those filters. Suggest the user relax a filter (area, budget or bedrooms)."
    return "\n\n".join(format_listing(row) for row in rows)
