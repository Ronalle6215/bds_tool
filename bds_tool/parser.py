"""BeautifulSoup parser for batdongsan.com.vn HTML pages."""
from __future__ import annotations

from datetime import datetime

from bs4 import BeautifulSoup

from bds_tool.models import (
    Listing,
    extract_phone_numbers,
    parse_area_to_m2,
    parse_price_per_m2,
    parse_price_to_billion,
)


# CSS selectors from batdongsan.com.vn
_LISTING_SELECTOR = "a.js__product-link-for-product-id"
_PRICE_SELECTOR = "span.re__card-config-price"
_AREA_SELECTOR = "span.re__card-config-area"
_PRICE_M2_SELECTOR = "span.re__card-config-price_per_m2"
_BEDROOMS_SELECTOR = "span.re__card-config-bedroom"
_TOILETS_SELECTOR = "span.re__card-config-toilet"
_LOCATION_SELECTOR = "div.re__card-location"
_DESC_SELECTOR = "div.re__card-description"
_AGENT_SELECTOR = "div.re__card-published-info-agent-profile-name"
_DATE_SELECTOR = "span.re__card-published-info-published-at"

# Ad patterns to filter out
_AD_KEYWORDS = ["vay mua nhà", "lãi suất", "tổng hợp lãi suất"]


def _get_text(element, selector: str) -> str:
    """Safely extract text from a child element."""
    found = element.find(selector.split(".")[-1], class_=".".join(selector.split(".")[1:])) if "." in selector else element.find(selector)
    # Use proper BS4 CSS selector approach
    return ""


def _safe_text(element, tag: str, class_name: str) -> str:
    """Extract text from element matching tag + class."""
    found = element.find(tag, class_=class_name)
    return found.get_text(strip=True) if found else ""


def _safe_find(element, tag: str, class_name: str):
    """Find child element by tag + class."""
    return element.find(tag, class_=class_name)


def parse_listings_from_html(html: str) -> list[Listing]:
    """Parse a single HTML page into a list of Listing objects.

    Args:
        html: Raw HTML content from batdongsan.com.vn listing page

    Returns:
        List of parsed Listing objects (ads filtered out)
    """
    soup = BeautifulSoup(html, "html.parser")
    listings: list[Listing] = []

    for card in soup.find_all("a", class_="js__product-link-for-product-id"):
        title = card.get("title", "")

        if _is_ad(title):
            continue

        price_raw = _safe_text(card, "span", "re__card-config-price")
        area_raw = _safe_text(card, "span", "re__card-config-area")
        price_m2_raw = _safe_text(card, "span", "re__card-config-price_per_m2")
        bedrooms_raw = _safe_text(card, "span", "re__card-config-bedroom")
        toilets_raw = _safe_text(card, "span", "re__card-config-toilet")
        location = _safe_text(card, "div", "re__card-location")
        description = _safe_text(card, "div", "re__card-description")
        agent_name = _safe_text(card, "div", "re__card-published-info-agent-profile-name")
        listing_date = _safe_text(card, "span", "re__card-published-info-published-at")

        href = card.get("href", "")
        url = f"https://batdongsan.com.vn{href}" if href and not href.startswith("http") else href

        phones = extract_phone_numbers(description) + extract_phone_numbers(title)

        listing = Listing(
            title=title,
            price_raw=price_raw,
            price_billion=parse_price_to_billion(price_raw),
            area_raw=area_raw,
            area_m2=parse_area_to_m2(area_raw),
            price_per_m2_raw=price_m2_raw,
            price_per_m2=parse_price_per_m2(price_m2_raw),
            bedrooms=bedrooms_raw or None,
            toilets=toilets_raw or None,
            location=location,
            description=description,
            agent_name=agent_name.lstrip("\u200e"),  # Remove invisible LTR mark
            listing_date=listing_date,
            url=url,
            phone_numbers=phones,
            scraped_at=datetime.now(),
        )
        listings.append(listing)

    return listings


def parse_all_pages(html_pages: list[str]) -> list[Listing]:
    """Parse multiple HTML pages into a flat list of Listings."""
    all_listings: list[Listing] = []
    for html in html_pages:
        all_listings.extend(parse_listings_from_html(html))
    return all_listings


def _is_ad(title: str) -> bool:
    """Check if a listing is actually an advertisement."""
    title_lower = title.lower()
    return any(kw in title_lower for kw in _AD_KEYWORDS)
