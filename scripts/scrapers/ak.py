"""AK Interactive paint scraper.

Note: AK Interactive doesn't provide hex codes on their website.
This scraper uses community-sourced data for color approximations.
"""

from .base import BaseScraper, PaintData


# AK Interactive 3rd Gen 정적 데이터 (커뮤니티 소스 + 추정값)
# 실제 사용 시 실물 샘플링으로 검증 필요
AK_3GEN_DATA = [
    {"code": "AK11001", "name": "White", "hex": "#ffffff"},
    {"code": "AK11002", "name": "Black", "hex": "#000000"},
    {"code": "AK11003", "name": "Grey", "hex": "#808080"},
    {"code": "AK11004", "name": "Dark Grey", "hex": "#4a4a4a"},
    {"code": "AK11005", "name": "Light Grey", "hex": "#b0b0b0"},
    {"code": "AK11006", "name": "Ivory", "hex": "#fffff0"},
    {"code": "AK11007", "name": "Pure Red", "hex": "#ff0000"},
    {"code": "AK11008", "name": "Carmine Red", "hex": "#960018"},
    {"code": "AK11009", "name": "Blood Red", "hex": "#880000"},
    {"code": "AK11010", "name": "Vermillion", "hex": "#e34234"},
    {"code": "AK11011", "name": "Scarlet Red", "hex": "#ff2400"},
    {"code": "AK11012", "name": "Orange", "hex": "#ff8000"},
    {"code": "AK11013", "name": "Light Orange", "hex": "#ffb366"},
    {"code": "AK11014", "name": "Deep Yellow", "hex": "#ffc000"},
    {"code": "AK11015", "name": "Yellow", "hex": "#ffff00"},
    {"code": "AK11016", "name": "Lemon Yellow", "hex": "#fff44f"},
    {"code": "AK11017", "name": "Ice Yellow", "hex": "#ffffc2"},
    {"code": "AK11018", "name": "Cream White", "hex": "#fffdd0"},
    {"code": "AK11019", "name": "Pale Sand", "hex": "#eae0c8"},
    {"code": "AK11020", "name": "Desert Sand", "hex": "#c2b280"},
    {"code": "AK11021", "name": "Buff", "hex": "#f0dc82"},
    {"code": "AK11022", "name": "Light Earth", "hex": "#b5651d"},
    {"code": "AK11023", "name": "Earth Brown", "hex": "#7b5544"},
    {"code": "AK11024", "name": "Dark Earth", "hex": "#5c4033"},
    {"code": "AK11025", "name": "Chocolate Brown", "hex": "#3d1c02"},
    {"code": "AK11026", "name": "Hull Red", "hex": "#7b1113"},
    {"code": "AK11027", "name": "Leather Brown", "hex": "#8b4513"},
    {"code": "AK11028", "name": "Flesh", "hex": "#ffcba4"},
    {"code": "AK11029", "name": "Light Flesh", "hex": "#ffe5d2"},
    {"code": "AK11030", "name": "Deep Flesh", "hex": "#c68642"},
    {"code": "AK11031", "name": "Dark Flesh", "hex": "#8d5524"},
    {"code": "AK11032", "name": "Lime Green", "hex": "#32cd32"},
    {"code": "AK11033", "name": "Grass Green", "hex": "#7cfc00"},
    {"code": "AK11034", "name": "Medium Green", "hex": "#3cb371"},
    {"code": "AK11035", "name": "Dark Green", "hex": "#006400"},
    {"code": "AK11036", "name": "Olive Green", "hex": "#556b2f"},
    {"code": "AK11037", "name": "Yellow Green", "hex": "#9acd32"},
    {"code": "AK11038", "name": "Intermediate Green", "hex": "#4b5320"},
    {"code": "AK11039", "name": "Russian Green", "hex": "#3d5229"},
    {"code": "AK11040", "name": "Deep Green", "hex": "#014421"},
    {"code": "AK11041", "name": "Turquoise", "hex": "#40e0d0"},
    {"code": "AK11042", "name": "Light Turquoise", "hex": "#7fffd4"},
    {"code": "AK11043", "name": "Sky Blue", "hex": "#87ceeb"},
    {"code": "AK11044", "name": "Light Blue", "hex": "#add8e6"},
    {"code": "AK11045", "name": "Medium Blue", "hex": "#0000cd"},
    {"code": "AK11046", "name": "Deep Blue", "hex": "#00008b"},
    {"code": "AK11047", "name": "Ultramarine", "hex": "#3f00ff"},
    {"code": "AK11048", "name": "Royal Blue", "hex": "#4169e1"},
    {"code": "AK11049", "name": "Insignia Blue", "hex": "#171f52"},
    {"code": "AK11050", "name": "Navy Blue", "hex": "#000080"},
    {"code": "AK11051", "name": "Violet", "hex": "#8b00ff"},
    {"code": "AK11052", "name": "Purple", "hex": "#800080"},
    {"code": "AK11053", "name": "Magenta", "hex": "#ff00ff"},
    {"code": "AK11054", "name": "Pink", "hex": "#ffc0cb"},
    {"code": "AK11055", "name": "Clear Red", "hex": "#cc0000"},
    {"code": "AK11056", "name": "Clear Orange", "hex": "#ff6600"},
    {"code": "AK11057", "name": "Clear Yellow", "hex": "#ffcc00"},
    {"code": "AK11058", "name": "Clear Green", "hex": "#00cc00"},
    {"code": "AK11059", "name": "Clear Blue", "hex": "#0066cc"},
    {"code": "AK11060", "name": "Clear Smoke", "hex": "#666666"},
]


class AKScraper(BaseScraper):
    """Scraper for AK Interactive 3rd Gen paints."""

    BRAND = "ak"

    def fetch_paints(self) -> list[PaintData]:
        """Return AK paints from static data."""
        paints = []
        index = 1

        for entry in AK_3GEN_DATA:
            name = entry['name']
            code = entry['code']
            paint_type = self._classify_type(name, "3rd Gen")

            # Clear 시리즈는 effect 타입
            if 'clear' in name.lower():
                paint_type = 'effect'

            paint = PaintData(
                id=self._generate_id(index),
                brand=self.BRAND,
                line="3rd Gen",
                type=paint_type,
                name_en=f"{name} ({code})",
                name_ko="",
                hex=entry['hex'],
                is_metallic='metal' in name.lower() or 'gold' in name.lower() or 'silver' in name.lower(),
                source_url="https://ak-interactive.com/"
            )
            paints.append(paint)
            index += 1

        return paints


if __name__ == "__main__":
    scraper = AKScraper()
    paints = scraper.fetch_paints()
    print(f"Fetched {len(paints)} AK Interactive paints")
    for p in paints[:5]:
        print(f"  - {p.name_en}: {p.hex} ({p.type})")
