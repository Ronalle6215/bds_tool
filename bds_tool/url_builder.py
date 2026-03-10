"""Build batdongsan.com.vn search URLs from user input."""
from __future__ import annotations

import re
import unicodedata

from bds_tool.config import BASE_URL, PROPERTY_TYPES


def slugify(text: str) -> str:
    """Convert text to URL-friendly slug.

    Handles Vietnamese characters:
        "Haven Park Residences" → "haven-park-residences"
        "Quận 2" → "quan-2"
        "Thủ Đức" → "thu-duc"
    """
    text = unicodedata.normalize("NFD", text)
    text = re.sub(r"[\u0300-\u036f]", "", text)
    text = text.replace("đ", "d").replace("Đ", "D")
    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9\s-]", "", text)
    text = re.sub(r"[\s_]+", "-", text)
    text = re.sub(r"-+", "-", text)
    return text.strip("-")


def build_search_url(
    address: str,
    property_type: str = "ban",
    category: str = "can-ho",
    page: int = 1,
) -> str:
    """Build a batdongsan.com.vn search URL.

    Args:
        address: Location or project name (e.g., "Haven Park", "Quận 7")
        property_type: "ban" or "cho-thue"
        category: Property category (e.g., "can-ho", "nha-rieng", "dat")
        page: Page number (1-indexed)

    Returns:
        Full URL string
    """
    type_map = PROPERTY_TYPES.get(property_type, PROPERTY_TYPES["ban"])
    type_slug = type_map.get(category, type_map.get("can-ho", "ban-can-ho-chung-cu"))
    address_slug = slugify(address)

    url = f"{BASE_URL}/{type_slug}-{address_slug}"
    if page > 1:
        url += f"/p{page}"
    return url


def build_search_urls(
    address: str,
    property_type: str = "ban",
    category: str = "can-ho",
    pages: int = 3,
) -> list[str]:
    """Build URLs for multiple pages."""
    return [
        build_search_url(address, property_type, category, page=i)
        for i in range(1, pages + 1)
    ]


def build_custom_urls(base_url: str, pages: int = 3) -> list[str]:
    """Build paginated URLs from a custom base URL.

    Useful when user provides a direct batdongsan.com.vn URL.
    """
    base_url = base_url.rstrip("/")
    urls = [base_url]
    for i in range(2, pages + 1):
        urls.append(f"{base_url}/p{i}")
    return urls
