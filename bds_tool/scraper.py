"""Playwright scraper for batdongsan.com.vn."""
from __future__ import annotations

import random
import time
from datetime import datetime
from pathlib import Path
from typing import Callable, Optional
from urllib.parse import urlparse

from bds_tool.config import (
    DEFAULT_DELAY_MAX,
    DEFAULT_DELAY_MIN,
    DEFAULT_TIMEOUT_MS,
    HTML_CACHE_DIR,
    MAX_RETRIES,
)


def _sanitize_filename(url: str, page_number: int) -> str:
    """Convert URL to a safe filename."""
    path = urlparse(url).path.strip("/")
    sanitized = path.replace("/", "-")
    return f"{sanitized}-p{page_number}.html"


def scrape_pages(
    urls: list[str],
    timeout: int = DEFAULT_TIMEOUT_MS,
    delay_range: tuple[int, int] = (DEFAULT_DELAY_MIN, DEFAULT_DELAY_MAX),
    save_html: bool = True,
    on_progress: Optional[Callable[[int, int, str], None]] = None,
) -> list[str]:
    """Scrape multiple pages using Playwright.

    Must run with GUI mode (headless=False) to bypass Cloudflare.

    Args:
        urls: List of URLs to scrape
        timeout: Page load timeout in milliseconds
        delay_range: Random delay between pages (min, max) in seconds
        save_html: Whether to save raw HTML to cache
        on_progress: Callback(current, total, url) for progress reporting

    Returns:
        List of HTML content strings
    """
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        raise RuntimeError(
            "Playwright is required. Install:\n"
            "  pip install playwright\n"
            "  playwright install chromium"
        )

    html_pages: list[str] = []

    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=False)
        context = browser.new_context(
            user_agent=(
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            )
        )
        page = context.new_page()

        for idx, url in enumerate(urls, 1):
            if on_progress:
                on_progress(idx, len(urls), url)

            html = _scrape_single_page(page, url, timeout)

            if html:
                html_pages.append(html)
                if save_html:
                    _save_html(url, html, idx)

            if idx < len(urls):
                delay = random.uniform(*delay_range)
                time.sleep(delay)

        context.close()
        browser.close()

    return html_pages


def _scrape_single_page(page, url: str, timeout: int) -> Optional[str]:
    """Scrape a single page with retry mechanism."""
    for attempt in range(MAX_RETRIES):
        try:
            page.goto(url, wait_until="domcontentloaded", timeout=timeout)
            page.wait_for_timeout(2000)
            return page.content()
        except Exception as e:
            if attempt == MAX_RETRIES - 1:
                return None
            time.sleep(3)
    return None


def _save_html(url: str, content: str, page_number: int) -> Path:
    """Save HTML content to cache directory."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{timestamp}_{_sanitize_filename(url, page_number)}"
    file_path = HTML_CACHE_DIR / filename
    file_path.write_text(content, encoding="utf-8")
    return file_path


def scrape_from_cache(cache_dir: Optional[Path] = None) -> list[str]:
    """Load HTML pages from cache directory for re-parsing."""
    cache_dir = cache_dir or HTML_CACHE_DIR
    html_pages = []
    for html_file in sorted(cache_dir.glob("*.html")):
        html_pages.append(html_file.read_text(encoding="utf-8"))
    return html_pages
