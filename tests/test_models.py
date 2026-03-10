"""Tests for data models and parsing utilities."""
from bds_tool.models import (
    parse_price_to_billion,
    parse_area_to_m2,
    parse_price_per_m2,
    extract_phone_numbers,
    Listing,
)


class TestParsePrice:
    def test_ty(self):
        assert parse_price_to_billion("3,05 tỷ") == 3.05

    def test_ty_integer(self):
        assert parse_price_to_billion("8,5 tỷ") == 8.5

    def test_trieu(self):
        assert parse_price_to_billion("850 triệu") == 0.85

    def test_negotiable(self):
        assert parse_price_to_billion("Giá thỏa thuận") is None

    def test_loan_ad(self):
        assert parse_price_to_billion("Vay mua nhà") is None

    def test_empty(self):
        assert parse_price_to_billion("") is None

    def test_none(self):
        assert parse_price_to_billion(None) is None


class TestParseArea:
    def test_integer(self):
        assert parse_area_to_m2("58 m²") == 58.0

    def test_decimal(self):
        assert parse_area_to_m2("121,75 m²") == 121.75

    def test_empty(self):
        assert parse_area_to_m2("") is None


class TestParsePricePerM2:
    def test_normal(self):
        assert parse_price_per_m2("52,59 tr/m²") == 52.59

    def test_large(self):
        assert parse_price_per_m2("69,82 tr/m²") == 69.82

    def test_empty(self):
        assert parse_price_per_m2("") is None


class TestExtractPhoneNumbers:
    def test_vn_mobile(self):
        phones = extract_phone_numbers("Liên hệ 0988 415 123 gặp Đức")
        assert "0988415123" in phones

    def test_plus84(self):
        phones = extract_phone_numbers("Call +84912345678")
        assert "0912345678" in phones

    def test_no_phone(self):
        phones = extract_phone_numbers("No phone here")
        assert phones == []

    def test_empty(self):
        phones = extract_phone_numbers("")
        assert phones == []

    def test_multiple(self):
        phones = extract_phone_numbers("0912345678 hoặc 0987654321")
        assert len(phones) == 2


class TestListingModel:
    def test_parse_bedrooms_int(self):
        l = Listing(title="Test", bedrooms=3, toilets=2)
        assert l.bedrooms == 3

    def test_parse_bedrooms_none(self):
        l = Listing(title="Test", bedrooms=None)
        assert l.bedrooms is None

    def test_parse_bedrooms_empty_string(self):
        l = Listing(title="Test", bedrooms="")
        assert l.bedrooms is None
