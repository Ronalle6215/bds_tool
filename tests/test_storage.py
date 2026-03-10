"""Tests for SQLite storage layer."""
import json
import tempfile
from datetime import datetime
from pathlib import Path

import pytest

from bds_tool.models import Listing
from bds_tool.storage import Storage


@pytest.fixture
def tmp_storage():
    """Create a storage with a temporary database."""
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "test.db"
        yield Storage(db_path=db_path)


@pytest.fixture
def sample_listings():
    return [
        Listing(
            title="Bán căn hộ 2PN Haven Park",
            price_raw="3,05 tỷ",
            price_billion=3.05,
            area_raw="58 m²",
            area_m2=58.0,
            price_per_m2_raw="52,59 tr/m²",
            price_per_m2=52.59,
            bedrooms=2,
            toilets=2,
            location="Xuân Quan, Văn Giang",
            agent_name="Nguyễn Văn A",
            phone_numbers=["0988123456"],
        ),
        Listing(
            title="Bán căn studio 30m2",
            price_raw="1,8 tỷ",
            price_billion=1.8,
            area_raw="30 m²",
            area_m2=30.0,
            bedrooms=1,
            toilets=1,
            location="Xuân Quan, Văn Giang",
            agent_name="Trần B",
        ),
    ]


class TestStorage:
    def test_save_and_get_listings(self, tmp_storage, sample_listings):
        saved = tmp_storage.save_listings(sample_listings, "Haven Park")
        assert saved == 2

        results = tmp_storage.get_listings(search_address="Haven Park")
        assert len(results) == 2

    def test_log_search(self, tmp_storage):
        tmp_storage.log_search("Haven Park", "ban", "can-ho", 3, 20)
        history = tmp_storage.get_search_history()
        assert len(history) == 1
        assert history[0]["address"] == "Haven Park"

    def test_get_contacts(self, tmp_storage, sample_listings):
        tmp_storage.save_listings(sample_listings, "Haven Park")
        contacts = tmp_storage.get_contacts("Haven Park")
        assert len(contacts) == 2

    def test_get_stats(self, tmp_storage, sample_listings):
        tmp_storage.save_listings(sample_listings, "Haven Park")
        stats = tmp_storage.get_stats("Haven Park")
        assert stats["total_listings"] == 2
        assert stats["avg_price_billion"] is not None

    def test_price_history(self, tmp_storage, sample_listings):
        tmp_storage.save_listings(sample_listings, "Haven Park")
        history = tmp_storage.get_price_history("Haven Park")
        assert len(history) == 1
        assert history[0]["count"] == 2

    def test_filter_by_address(self, tmp_storage, sample_listings):
        tmp_storage.save_listings(sample_listings, "Haven Park")
        tmp_storage.save_listings(
            [Listing(title="Other", price_billion=5.0, location="Q7")],
            "Quận 7",
        )
        haven = tmp_storage.get_listings(search_address="Haven Park")
        assert len(haven) == 2
        q7 = tmp_storage.get_listings(search_address="Quận 7")
        assert len(q7) == 1
