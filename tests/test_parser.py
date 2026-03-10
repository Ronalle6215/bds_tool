"""Tests for HTML parser using sample HTML."""
from bds_tool.parser import parse_listings_from_html


SAMPLE_HTML = """
<html>
<body>
<div class="js__card">
<a class="js__product-link-for-product-id" title="Bán căn hộ 2PN 58m2 Haven Park" href="/ban-can-ho-12345.html">
  <span class="re__card-config-price">3,05 tỷ</span>
  <span class="re__card-config-area">58 m²</span>
  <span class="re__card-config-price_per_m2">52,59 tr/m²</span>
  <span class="re__card-config-bedroom">2</span>
  <span class="re__card-config-toilet">2</span>
  <div class="re__card-location">Xuân Quan, Văn Giang</div>
  <div class="re__card-description">Chính chủ bán căn hộ. LH 0988123456</div>
  <div class="re__card-published-info-agent-profile-name">‎Nguyễn Văn A</div>
  <span class="re__card-published-info-published-at">Đăng hôm nay</span>
</a>
</div>

<div class="js__card">
<a class="js__product-link-for-product-id" title="Tổng hợp lãi suất vay mua bất động sản" href="/vay-mua-nha.html">
  <span class="re__card-config-price">Vay mua nhà</span>
  <div class="re__card-description">Hỗ trợ vay mua nhà</div>
</a>
</div>

<div class="js__card">
<a class="js__product-link-for-product-id" title="Bán studio 30m2 giá tốt" href="/ban-can-ho-67890.html">
  <span class="re__card-config-price">1,8 tỷ</span>
  <span class="re__card-config-area">30 m²</span>
  <span class="re__card-config-price_per_m2">60 tr/m²</span>
  <span class="re__card-config-bedroom">1</span>
  <span class="re__card-config-toilet">1</span>
  <div class="re__card-location">Xuân Quan, Văn Giang</div>
  <span class="re__card-published-info-published-at">Đăng hôm qua</span>
</a>
</div>
</body>
</html>
"""


class TestParser:
    def test_parse_count(self):
        listings = parse_listings_from_html(SAMPLE_HTML)
        # Should be 2: the ad (lãi suất) should be filtered out
        assert len(listings) == 2

    def test_parse_title(self):
        listings = parse_listings_from_html(SAMPLE_HTML)
        assert "Haven Park" in listings[0].title

    def test_parse_price(self):
        listings = parse_listings_from_html(SAMPLE_HTML)
        assert listings[0].price_raw == "3,05 tỷ"
        assert listings[0].price_billion == 3.05

    def test_parse_area(self):
        listings = parse_listings_from_html(SAMPLE_HTML)
        assert listings[0].area_m2 == 58.0

    def test_parse_bedrooms(self):
        listings = parse_listings_from_html(SAMPLE_HTML)
        assert listings[0].bedrooms == 2

    def test_parse_location(self):
        listings = parse_listings_from_html(SAMPLE_HTML)
        assert "Xuân Quan" in listings[0].location

    def test_ad_filtered(self):
        listings = parse_listings_from_html(SAMPLE_HTML)
        titles = [l.title for l in listings]
        assert not any("lãi suất" in t.lower() for t in titles)

    def test_phone_extracted(self):
        listings = parse_listings_from_html(SAMPLE_HTML)
        assert "0988123456" in listings[0].phone_numbers

    def test_url_built(self):
        listings = parse_listings_from_html(SAMPLE_HTML)
        assert "batdongsan.com.vn" in listings[0].url

    def test_agent_name_clean(self):
        listings = parse_listings_from_html(SAMPLE_HTML)
        assert listings[0].agent_name == "Nguyễn Văn A"
        assert "\u200e" not in listings[0].agent_name
