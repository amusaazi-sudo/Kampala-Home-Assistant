import json
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).parent
DB_PATH = BASE_DIR / "real_estate.db"
DATA_PATH = BASE_DIR / "data" / "listings.json"


def get_connection():
    """Open a connection where rows behave like dictionaries."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create the listings table and fill it with sample data the first time."""
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS listings (
                id INTEGER PRIMARY KEY,
                title TEXT NOT NULL,
                area TEXT NOT NULL,
                property_type TEXT NOT NULL,   -- apartment, house, room, land
                listing_type TEXT NOT NULL,    -- rent or sale
                price_ugx INTEGER NOT NULL,    -- monthly rent, or sale price
                bedrooms INTEGER,
                bathrooms INTEGER,
                furnished INTEGER DEFAULT 0,   -- 1 = yes, 0 = no
                amenities TEXT,
                description TEXT
            )
        """)

        count = conn.execute("SELECT COUNT(*) FROM listings").fetchone()[0]
        if count == 0:
            listings = json.loads(DATA_PATH.read_text(encoding="utf-8"))
            conn.executemany("""
                INSERT INTO listings
                (id, title, area, property_type, listing_type, price_ugx,
                 bedrooms, bathrooms, furnished, amenities, description)
                VALUES
                (:id, :title, :area, :property_type, :listing_type, :price_ugx,
                 :bedrooms, :bathrooms, :furnished, :amenities, :description)
            """, listings)
            print(f"Seeded {len(listings)} listings.")


if __name__ == "__main__":
    init_db()
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT id, title, area, listing_type, price_ugx FROM listings"
        ).fetchall()
        for row in rows:
            print(f"{row['id']:>2} | {row['area']:<8} | {row['listing_type']:<4} | "
                  f"UGX {row['price_ugx']:>13,} | {row['title']}")