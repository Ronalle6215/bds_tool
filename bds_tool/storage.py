"""SQLite storage layer for BDS Tool."""
from __future__ import annotations

import json
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Optional

from bds_tool.config import DB_PATH
from bds_tool.models import Listing, PriceSummary


_CREATE_TABLES_SQL = """
CREATE TABLE IF NOT EXISTS listings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    price_raw TEXT,
    price_billion REAL,
    area_raw TEXT,
    area_m2 REAL,
    price_per_m2_raw TEXT,
    price_per_m2 REAL,
    bedrooms INTEGER,
    toilets INTEGER,
    location TEXT,
    description TEXT,
    agent_name TEXT,
    listing_date TEXT,
    url TEXT,
    phone_numbers TEXT,
    scraped_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    search_address TEXT
);

CREATE TABLE IF NOT EXISTS search_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    address TEXT NOT NULL,
    property_type TEXT,
    category TEXT,
    pages INTEGER,
    total_results INTEGER,
    searched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_listings_location ON listings(location);
CREATE INDEX IF NOT EXISTS idx_listings_scraped_at ON listings(scraped_at);
CREATE INDEX IF NOT EXISTS idx_listings_search_address ON listings(search_address);
"""


class Storage:
    """SQLite storage for listings and search history."""

    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = db_path or DB_PATH
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _init_db(self):
        with self._connect() as conn:
            conn.executescript(_CREATE_TABLES_SQL)

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        return conn

    def save_listings(self, listings: list[Listing], search_address: str) -> int:
        """Save listings to database. Returns number saved."""
        with self._connect() as conn:
            for listing in listings:
                conn.execute(
                    """INSERT INTO listings
                    (title, price_raw, price_billion, area_raw, area_m2,
                     price_per_m2_raw, price_per_m2, bedrooms, toilets,
                     location, description, agent_name, listing_date,
                     url, phone_numbers, scraped_at, search_address)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (
                        listing.title,
                        listing.price_raw,
                        listing.price_billion,
                        listing.area_raw,
                        listing.area_m2,
                        listing.price_per_m2_raw,
                        listing.price_per_m2,
                        listing.bedrooms,
                        listing.toilets,
                        listing.location,
                        listing.description,
                        listing.agent_name,
                        listing.listing_date,
                        listing.url,
                        json.dumps(listing.phone_numbers),
                        listing.scraped_at.isoformat(),
                        search_address,
                    ),
                )
            conn.commit()
        return len(listings)

    def log_search(
        self, address: str, property_type: str, category: str, pages: int, total: int
    ):
        """Log a search operation."""
        with self._connect() as conn:
            conn.execute(
                """INSERT INTO search_history
                (address, property_type, category, pages, total_results)
                VALUES (?, ?, ?, ?, ?)""",
                (address, property_type, category, pages, total),
            )
            conn.commit()

    def get_listings(
        self,
        search_address: Optional[str] = None,
        location: Optional[str] = None,
        limit: int = 100,
    ) -> list[dict]:
        """Query listings with optional filters."""
        query = "SELECT * FROM listings WHERE 1=1"
        params: list = []

        if search_address:
            query += " AND search_address LIKE ?"
            params.append(f"%{search_address}%")
        if location:
            query += " AND location LIKE ?"
            params.append(f"%{location}%")

        query += " ORDER BY scraped_at DESC LIMIT ?"
        params.append(limit)

        with self._connect() as conn:
            rows = conn.execute(query, params).fetchall()
            return [dict(r) for r in rows]

    def get_contacts(self, search_address: Optional[str] = None) -> list[dict]:
        """Get unique agents with phone numbers."""
        query = """
            SELECT DISTINCT agent_name, phone_numbers, location, search_address
            FROM listings
            WHERE agent_name != '' AND agent_name IS NOT NULL
        """
        params: list = []
        if search_address:
            query += " AND search_address LIKE ?"
            params.append(f"%{search_address}%")

        query += " ORDER BY agent_name"

        with self._connect() as conn:
            rows = conn.execute(query, params).fetchall()
            results = []
            seen = set()
            for r in rows:
                row_dict = dict(r)
                name = row_dict["agent_name"]
                if name not in seen:
                    seen.add(name)
                    row_dict["phone_numbers"] = json.loads(
                        row_dict.get("phone_numbers") or "[]"
                    )
                    results.append(row_dict)
            return results

    def get_price_history(self, search_address: str) -> list[dict]:
        """Get price data grouped by scrape date for trend analysis."""
        query = """
            SELECT
                DATE(scraped_at) as date,
                COUNT(*) as count,
                AVG(price_billion) as avg_price,
                MIN(price_billion) as min_price,
                MAX(price_billion) as max_price,
                AVG(price_per_m2) as avg_price_per_m2
            FROM listings
            WHERE search_address LIKE ?
              AND price_billion IS NOT NULL
            GROUP BY DATE(scraped_at)
            ORDER BY date
        """
        with self._connect() as conn:
            rows = conn.execute(query, (f"%{search_address}%",)).fetchall()
            return [dict(r) for r in rows]

    def get_search_history(self, limit: int = 20) -> list[dict]:
        """Get recent search history."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM search_history ORDER BY searched_at DESC LIMIT ?",
                (limit,),
            ).fetchall()
            return [dict(r) for r in rows]

    def get_stats(self, search_address: Optional[str] = None) -> dict:
        """Get overall statistics."""
        with self._connect() as conn:
            base_where = "WHERE search_address LIKE ?" if search_address else ""
            params = [f"%{search_address}%"] if search_address else []

            total = conn.execute(
                f"SELECT COUNT(*) FROM listings {base_where}", params
            ).fetchone()[0]

            price_stats = conn.execute(
                f"""SELECT
                    AVG(price_billion) as avg_price,
                    MIN(price_billion) as min_price,
                    MAX(price_billion) as max_price,
                    AVG(price_per_m2) as avg_price_per_m2
                FROM listings
                {base_where}
                {"AND" if base_where else "WHERE"} price_billion IS NOT NULL""",
                params,
            ).fetchone()

            searches = conn.execute(
                "SELECT COUNT(*) FROM search_history"
            ).fetchone()[0]

            return {
                "total_listings": total,
                "total_searches": searches,
                "avg_price_billion": price_stats["avg_price"],
                "min_price_billion": price_stats["min_price"],
                "max_price_billion": price_stats["max_price"],
                "avg_price_per_m2": price_stats["avg_price_per_m2"],
            }
