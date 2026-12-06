from langchain_core.tools import tool

from database import get_connection
from tools.formatting import format_listing


@tool
def get_property_details(listing_id: int) -> str:
    """Get the full details of one listing, including its description.

    Use this when the user asks about a specific property, e.g. "tell me more
    about the Naalya house" or "what about ID 7". listing_id is the number
    shown as [ID x] in search results.
    """
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM listings WHERE id = ?", (listing_id,)
        ).fetchone()

    if row is None:
        return f"No listing found with ID {listing_id}. Search again to get valid IDs."
    return f"{format_listing(row)}\n  Description: {row['description']}"