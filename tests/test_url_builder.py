"""Tests for URL builder."""
from bds_tool.url_builder import slugify, build_search_url, build_search_urls, build_custom_urls


def test_slugify_english():
    assert slugify("Haven Park Residences") == "haven-park-residences"


def test_slugify_vietnamese():
    assert slugify("Quận 2") == "quan-2"
    assert slugify("Thủ Đức") == "thu-duc"


def test_slugify_special_chars():
    assert slugify("Ecopark - Tòa H2") == "ecopark-toa-h2"


def test_build_search_url_page_1():
    url = build_search_url("haven-park-residences", page=1)
    assert "ban-can-ho-chung-cu-haven-park-residences" in url
    assert "/p1" not in url


def test_build_search_url_page_2():
    url = build_search_url("haven-park", page=2)
    assert url.endswith("/p2")


def test_build_search_url_cho_thue():
    url = build_search_url("quan-7", property_type="cho-thue", category="can-ho")
    assert "cho-thue-can-ho-chung-cu" in url


def test_build_search_urls_multiple():
    urls = build_search_urls("test", pages=3)
    assert len(urls) == 3
    assert "/p2" in urls[1]
    assert "/p3" in urls[2]


def test_build_custom_urls():
    base = "https://batdongsan.com.vn/ban-can-ho-chung-cu-quan-2"
    urls = build_custom_urls(base, pages=3)
    assert len(urls) == 3
    assert urls[0] == base
    assert urls[1].endswith("/p2")
    assert urls[2].endswith("/p3")
