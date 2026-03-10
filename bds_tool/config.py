"""Configuration constants and paths."""
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
HTML_CACHE_DIR = DATA_DIR / "html_cache"
DB_PATH = DATA_DIR / "bds.db"

BASE_URL = "https://batdongsan.com.vn"

# Property type slugs
PROPERTY_TYPES = {
    "ban": {
        "can-ho": "ban-can-ho-chung-cu",
        "nha-rieng": "ban-nha-rieng",
        "nha-biet-thu": "ban-nha-biet-thu-lien-ke",
        "nha-pho": "ban-nha-mat-pho",
        "dat": "ban-dat",
        "dat-nen": "ban-dat-nen-du-an",
        "trang-trai": "ban-trang-trai-khu-nghi-duong",
        "kho-xuong": "ban-kho-nha-xuong",
        "khac": "ban-loai-bat-dong-san-khac",
    },
    "cho-thue": {
        "can-ho": "cho-thue-can-ho-chung-cu",
        "nha-rieng": "cho-thue-nha-rieng",
        "nha-pho": "cho-thue-nha-mat-pho",
        "van-phong": "cho-thue-van-phong",
        "cua-hang": "cho-thue-cua-hang-ki-ot",
        "kho-xuong": "cho-thue-kho-nha-xuong",
        "dat": "cho-thue-dat",
        "phong-tro": "cho-thue-phong-tro",
    },
}

# Default scraping settings
DEFAULT_PAGES = 3
DEFAULT_TIMEOUT_MS = 120_000
DEFAULT_DELAY_MIN = 2
DEFAULT_DELAY_MAX = 5
MAX_RETRIES = 3

# Ensure data directories exist
DATA_DIR.mkdir(exist_ok=True)
HTML_CACHE_DIR.mkdir(parents=True, exist_ok=True)
