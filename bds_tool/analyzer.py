"""Price analysis and statistics for BDS Tool."""
from __future__ import annotations

from typing import Optional

import pandas as pd

from bds_tool.storage import Storage


def get_price_trend(storage: Storage, search_address: str) -> pd.DataFrame:
    """Get price trends over time for a location.

    Returns DataFrame with columns:
        date, count, avg_price, min_price, max_price, avg_price_per_m2
    """
    history = storage.get_price_history(search_address)
    if not history:
        return pd.DataFrame()
    return pd.DataFrame(history)


def get_listings_dataframe(
    storage: Storage,
    search_address: Optional[str] = None,
    limit: int = 500,
) -> pd.DataFrame:
    """Get listings as a pandas DataFrame for analysis."""
    listings = storage.get_listings(search_address=search_address, limit=limit)
    if not listings:
        return pd.DataFrame()
    df = pd.DataFrame(listings)
    return df


def compare_by_bedrooms(storage: Storage, search_address: str) -> pd.DataFrame:
    """Compare prices grouped by number of bedrooms."""
    df = get_listings_dataframe(storage, search_address)
    if df.empty or "bedrooms" not in df.columns:
        return pd.DataFrame()

    df = df[df["price_billion"].notna() & df["bedrooms"].notna()]
    if df.empty:
        return pd.DataFrame()

    return (
        df.groupby("bedrooms")
        .agg(
            count=("price_billion", "count"),
            avg_price=("price_billion", "mean"),
            min_price=("price_billion", "min"),
            max_price=("price_billion", "max"),
            avg_area=("area_m2", "mean"),
            avg_price_m2=("price_per_m2", "mean"),
        )
        .round(2)
        .reset_index()
    )


def export_to_csv(
    storage: Storage,
    output_path: str,
    search_address: Optional[str] = None,
) -> str:
    """Export listings to CSV file."""
    df = get_listings_dataframe(storage, search_address)
    if df.empty:
        return ""

    cols_to_drop = ["id", "description"]
    df = df.drop(columns=[c for c in cols_to_drop if c in df.columns], errors="ignore")
    df.to_csv(output_path, index=False, encoding="utf-8-sig")
    return output_path
