"""Pydantic data models for BDS Tool."""
from __future__ import annotations

import re
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, field_validator


class Listing(BaseModel):
    """A single real estate listing."""

    title: str
    price_raw: str = ""
    price_billion: Optional[float] = None
    area_raw: str = ""
    area_m2: Optional[float] = None
    price_per_m2_raw: str = ""
    price_per_m2: Optional[float] = None
    bedrooms: Optional[int] = None
    toilets: Optional[int] = None
    location: str = ""
    description: str = ""
    agent_name: str = ""
    listing_date: str = ""
    url: str = ""
    phone_numbers: list[str] = Field(default_factory=list)
    scraped_at: datetime = Field(default_factory=datetime.now)

    @field_validator("bedrooms", "toilets", mode="before")
    @classmethod
    def parse_int_or_none(cls, v):
        if v is None or v == "None" or v == "":
            return None
        try:
            return int(v)
        except (ValueError, TypeError):
            return None


class SearchQuery(BaseModel):
    """Search parameters."""

    address: str
    property_type: str = "ban"
    category: str = "can-ho"
    pages: int = 3
    custom_url: Optional[str] = None


class SearchResult(BaseModel):
    """Result of a search operation."""

    query: SearchQuery
    listings: list[Listing] = Field(default_factory=list)
    scraped_at: datetime = Field(default_factory=datetime.now)

    @property
    def total(self) -> int:
        return len(self.listings)


class PriceSummary(BaseModel):
    """Price summary for a location/time period."""

    location: str
    date: str
    count: int = 0
    avg_price: Optional[float] = None
    min_price: Optional[float] = None
    max_price: Optional[float] = None
    median_price: Optional[float] = None
    avg_price_per_m2: Optional[float] = None


def parse_price_to_billion(raw: str) -> Optional[float]:
    """Parse Vietnamese price text to billion VND.

    Examples:
        "3,05 tỷ" → 3.05
        "850 triệu" → 0.85
        "8,5 tỷ" → 8.5
        "Giá thỏa thuận" → None
    """
    if not raw or "thỏa thuận" in raw.lower() or "vay" in raw.lower():
        return None
    raw = raw.strip()

    ty_match = re.search(r"([\d.,]+)\s*tỷ", raw, re.IGNORECASE)
    if ty_match:
        num_str = ty_match.group(1).replace(".", "").replace(",", ".")
        try:
            return float(num_str)
        except ValueError:
            return None

    trieu_match = re.search(r"([\d.,]+)\s*tri[ệe]u", raw, re.IGNORECASE)
    if trieu_match:
        num_str = trieu_match.group(1).replace(".", "").replace(",", ".")
        try:
            return float(num_str) / 1000
        except ValueError:
            return None

    return None


def parse_area_to_m2(raw: str) -> Optional[float]:
    """Parse area text to m².

    Examples:
        "58 m²" → 58.0
        "121,75 m²" → 121.75
    """
    if not raw:
        return None
    match = re.search(r"([\d.,]+)\s*m", raw)
    if match:
        num_str = match.group(1).replace(".", "").replace(",", ".")
        try:
            return float(num_str)
        except ValueError:
            return None
    return None


def parse_price_per_m2(raw: str) -> Optional[float]:
    """Parse price/m² text to triệu/m².

    Examples:
        "52,59 tr/m²" → 52.59
        "69,82 tr/m²" → 69.82
    """
    if not raw:
        return None
    match = re.search(r"([\d.,]+)\s*tr/m", raw)
    if match:
        num_str = match.group(1).replace(".", "").replace(",", ".")
        try:
            return float(num_str)
        except ValueError:
            return None
    return None


def extract_phone_numbers(text: str) -> list[str]:
    """Extract Vietnamese phone numbers from text.

    Patterns: 0xxx xxx xxx, 0xxxxxxxxx, +84xxxxxxxxx
    """
    if not text:
        return []
    patterns = [
        r"(?:\+84|0)\d{9,10}",
        r"(?:\+84|0)\d{3}[\s.-]?\d{3}[\s.-]?\d{3,4}",
    ]
    numbers = set()
    for pattern in patterns:
        for match in re.finditer(pattern, text):
            clean = re.sub(r"[\s.\-]", "", match.group())
            if clean.startswith("+84"):
                clean = "0" + clean[3:]
            if 10 <= len(clean) <= 11:
                numbers.add(clean)
    return sorted(numbers)
