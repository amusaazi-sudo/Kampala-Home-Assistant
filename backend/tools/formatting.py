def format_listing(row) -> str:
    """Turn one database row into a short, readable text block for the LLM."""
    price = f"UGX {row['price_ugx']:,}"
    if row["listing_type"] == "rent":
        price += " per month"
    furnished = "furnished" if row["furnished"] else "unfurnished"
    return (
        f"[ID {row['id']}] {row['title']} - {row['area']}\n"
        f"  {row['listing_type'].upper()} | {price} | {row['bedrooms']} bed, "
        f"{row['bathrooms']} bath | {furnished}\n"
        f"  Amenities: {row['amenities']}"
    )