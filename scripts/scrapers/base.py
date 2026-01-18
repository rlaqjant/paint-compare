"""Base scraper class for paint data collection."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional
import requests
import time


@dataclass
class PaintData:
    """Standardized paint data structure."""
    id: str
    brand: str
    line: str
    type: str
    name_en: str
    name_ko: str  # 한국어 이름 (수동 입력 또는 빈 문자열)
    hex: Optional[str]
    is_metallic: bool = False
    source_url: str = ""

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "brand": self.brand,
            "line": self.line,
            "type": self.type,
            "name_en": self.name_en,
            "name_ko": self.name_ko,
            "hex": self.hex,
            "swatch_confidence": 0.7,  # 기본값, 검증 후 조정
            "source_url": self.source_url
        }


class BaseScraper(ABC):
    """Abstract base class for paint scrapers."""

    BRAND: str = ""
    BASE_URL: str = ""

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        })

    @abstractmethod
    def fetch_paints(self) -> list[PaintData]:
        """Fetch all paints from the source."""
        pass

    def _request(self, url: str, delay: float = 1.0) -> requests.Response:
        """Make a rate-limited request."""
        time.sleep(delay)
        response = self.session.get(url, timeout=30)
        response.raise_for_status()
        return response

    def _generate_id(self, index: int) -> str:
        """Generate a paint ID."""
        prefix = {
            'citadel': 'cit',
            'vallejo': 'val',
            'army-painter': 'ap',
            'ak': 'ak'
        }.get(self.BRAND, 'unk')
        return f"{prefix}-{index:03d}"

    def _classify_type(self, name: str, line: str) -> str:
        """Classify paint type based on name and line."""
        name_lower = name.lower()
        line_lower = line.lower()

        if any(w in name_lower or w in line_lower for w in ['shade', 'wash']):
            return 'wash'
        if any(w in name_lower or w in line_lower for w in ['contrast']):
            return 'contrast'
        if any(w in name_lower or w in line_lower for w in ['metal', 'gold', 'silver', 'copper', 'bronze']):
            return 'metallic'
        if any(w in name_lower or w in line_lower for w in ['technical', 'texture']):
            return 'technical'
        if any(w in name_lower or w in line_lower for w in ['dry']):
            return 'dry'
        if any(w in name_lower or w in line_lower for w in ['ink']):
            return 'ink'
        if any(w in name_lower or w in line_lower for w in ['air']):
            return 'air'
        if any(w in name_lower or w in line_lower for w in ['layer']):
            return 'layer'
        if any(w in name_lower or w in line_lower for w in ['base']):
            return 'base'

        return 'base'  # default
