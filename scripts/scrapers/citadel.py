"""Citadel paint scraper using kalamitykas/citadelcolourfinder data."""

from .base import BaseScraper, PaintData


class CitadelScraper(BaseScraper):
    """Scraper for Games Workshop Citadel paints."""

    BRAND = "citadel"
    BASE_URL = "https://kalamitykas.github.io/citadelcolourfinder/paints.json"

    # 타입 매핑
    TYPE_MAP = {
        'base': 'base',
        'layer': 'layer',
        'shade': 'wash',
        'dry': 'dry',
        'technical': 'technical',
        'contrast': 'contrast',
        'air': 'air',
        'edge': 'layer',  # Edge는 Layer의 서브타입
        'texture': 'technical',
    }

    def fetch_paints(self) -> list[PaintData]:
        """Fetch Citadel paints from citadelcolourfinder."""
        response = self._request(self.BASE_URL, delay=0.5)
        data = response.json()

        paints = []
        index = 1

        for entry in data:
            name = entry.get('name', '')
            paint_type = entry.get('type', 'base').lower()
            hex_code = entry.get('hex')
            is_metallic = entry.get('metallic', False)

            # 타입 정규화
            normalized_type = self.TYPE_MAP.get(paint_type, 'base')
            if is_metallic:
                normalized_type = 'metallic'

            # hex 코드 정규화
            if hex_code and not hex_code.startswith('#'):
                hex_code = f"#{hex_code}"

            paint = PaintData(
                id=self._generate_id(index),
                brand=self.BRAND,
                line=paint_type.capitalize(),
                type=normalized_type,
                name_en=name,
                name_ko="",  # 수동 입력 필요
                hex=hex_code if hex_code else None,
                is_metallic=is_metallic,
                source_url="https://www.games-workshop.com/"
            )
            paints.append(paint)
            index += 1

        return paints


if __name__ == "__main__":
    scraper = CitadelScraper()
    paints = scraper.fetch_paints()
    print(f"Fetched {len(paints)} Citadel paints")
    for p in paints[:5]:
        print(f"  - {p.name_en}: {p.hex} ({p.type})")
