"""Vallejo paint scraper using redgrimm paint-conversion data."""

from bs4 import BeautifulSoup
from .base import BaseScraper, PaintData


class VallejoScraper(BaseScraper):
    """Scraper for Vallejo Game Color paints."""

    BRAND = "vallejo"
    BASE_URL = "https://redgrimm.github.io/paint-conversion/vallejo-game.html"

    def fetch_paints(self) -> list[PaintData]:
        """Fetch Vallejo Game Color paints from redgrimm."""
        response = self._request(self.BASE_URL, delay=0.5)
        soup = BeautifulSoup(response.text, 'lxml')

        paints = []
        index = 1

        # 테이블에서 데이터 추출
        table = soup.find('table')
        if not table:
            return paints

        rows = table.find_all('tr')[1:]  # 헤더 제외

        for row in rows:
            cells = row.find_all('td')
            if len(cells) < 2:
                continue

            # 첫 번째 셀: 페인트 이름과 HEX
            first_cell = cells[0]
            name = first_cell.get_text(strip=True)

            # 색상 셀에서 HEX 추출 (style 또는 data 속성)
            hex_code = None
            style = first_cell.get('style', '')
            if 'background' in style:
                # background: #ffffff 형태에서 추출
                import re
                match = re.search(r'#([0-9a-fA-F]{6})', style)
                if match:
                    hex_code = f"#{match.group(1)}"

            # data-hex 속성 확인
            if not hex_code:
                hex_code = first_cell.get('data-hex')

            # 링크에서 HEX 추출 시도
            if not hex_code:
                link = first_cell.find('a')
                if link and link.get('href'):
                    import re
                    match = re.search(r'#([0-9a-fA-F]{6})', link.get('href', ''))
                    if match:
                        hex_code = f"#{match.group(1)}"

            # 타입 분류
            paint_type = self._classify_vallejo_type(name)

            paint = PaintData(
                id=self._generate_id(index),
                brand=self.BRAND,
                line="Game Color",
                type=paint_type,
                name_en=name,
                name_ko="",
                hex=hex_code,
                is_metallic='metal' in name.lower() or 'gold' in name.lower() or 'silver' in name.lower(),
                source_url="https://acrylicosvallejo.com/"
            )
            paints.append(paint)
            index += 1

        return paints

    def _classify_vallejo_type(self, name: str) -> str:
        """Classify Vallejo paint type."""
        name_lower = name.lower()
        if 'ink' in name_lower:
            return 'ink'
        if 'wash' in name_lower:
            return 'wash'
        if any(m in name_lower for m in ['metal', 'gold', 'silver', 'copper', 'bronze', 'chrome']):
            return 'metallic'
        if 'fluo' in name_lower:
            return 'effect'
        return 'base'


# 정적 데이터 (redgrimm에서 추출)
VALLEJO_GAME_COLOR_DATA = [
    {"name": "Dead White", "hex": "#ffffff"},
    {"name": "Pale Flesh", "hex": "#f6bdb3"},
    {"name": "Elf Skintone", "hex": "#f8a070"},
    {"name": "Moon Yellow", "hex": "#fff103"},
    {"name": "Sun Yellow", "hex": "#ffcf07"},
    {"name": "Gold Yellow", "hex": "#fdb318"},
    {"name": "Orange Fire", "hex": "#f1652e"},
    {"name": "Hot Orange", "hex": "#e43027"},
    {"name": "Bloody Red", "hex": "#bf282e"},
    {"name": "Gory Red", "hex": "#810504"},
    {"name": "Scarlet Red", "hex": "#741330"},
    {"name": "Squid Pink", "hex": "#da7fb5"},
    {"name": "Warlord Purple", "hex": "#7d1a44"},
    {"name": "Hexed Lichen", "hex": "#34274d"},
    {"name": "Royal Purple", "hex": "#23264f"},
    {"name": "Dark Blue", "hex": "#2b265d"},
    {"name": "Stormy Blue", "hex": "#1f1a4f"},
    {"name": "Night Blue", "hex": "#19183f"},
    {"name": "Imperial Blue", "hex": "#211a4b"},
    {"name": "Magic Blue", "hex": "#024381"},
    {"name": "Ultramarine Blue", "hex": "#373592"},
    {"name": "Electric Blue", "hex": "#008cbf"},
    {"name": "Turquoise", "hex": "#03676f"},
    {"name": "Foul Green", "hex": "#239378"},
    {"name": "Jade Green", "hex": "#128379"},
    {"name": "Scurvy Green", "hex": "#09474e"},
    {"name": "Dark Green", "hex": "#083c2a"},
    {"name": "Sick Green", "hex": "#096638"},
    {"name": "Goblin Green", "hex": "#23743c"},
    {"name": "Camouflage Green", "hex": "#71753a"},
    {"name": "Scorpion Green", "hex": "#48b851"},
    {"name": "Livery Green", "hex": "#9ece65"},
    {"name": "Bone White", "hex": "#e8be86"},
    {"name": "Dead Flesh", "hex": "#bcb686"},
    {"name": "Bronze Fleshtone", "hex": "#db945c"},
    {"name": "Filthy Brown", "hex": "#f58d2b"},
    {"name": "Scrofulous Brown", "hex": "#d68030"},
    {"name": "Plague Brown", "hex": "#cc9b34"},
    {"name": "Leather Brown", "hex": "#7b5d2a"},
    {"name": "Dwarf Skin", "hex": "#cc7c67"},
    {"name": "Parasite Brown", "hex": "#b1481f"},
    {"name": "Beasty Brown", "hex": "#55432d"},
    {"name": "Dark Fleshtone", "hex": "#4f2b26"},
    {"name": "Charred Brown", "hex": "#39343b"},
    {"name": "Ghost Grey", "hex": "#a7c5db"},
    {"name": "Wolf Grey", "hex": "#90a2bc"},
    {"name": "Sombre Grey", "hex": "#4c5c7d"},
    {"name": "Stonewall Grey", "hex": "#828e95"},
    {"name": "Cold Grey", "hex": "#54646d"},
    {"name": "Black", "hex": "#000000"},
    {"name": "Khaki", "hex": "#8c806d"},
    {"name": "Earth", "hex": "#6f563d"},
    {"name": "Desert Yellow", "hex": "#8e7845"},
    {"name": "Yellow Olive", "hex": "#063b2f"},
    {"name": "Terracotta", "hex": "#6b1306"},
    {"name": "Tan", "hex": "#9f4746"},
    {"name": "Cayman Green", "hex": "#285648"},
    {"name": "Smokey Ink", "hex": "#2b2325"},
    {"name": "Glacier Blue", "hex": "#acd0ee"},
    {"name": "Verdigris", "hex": "#b3ceca"},
    {"name": "Pale Yellow", "hex": "#d5c179"},
    {"name": "Elfic Flesh", "hex": "#cdc29c"},
    {"name": "Cadmium Skin", "hex": "#fab78a"},
    {"name": "Rosy Flesh", "hex": "#f89e84"},
    {"name": "Off White", "hex": "#f5f4da"},
    {"name": "Steel Grey", "hex": "#64889d"},
    {"name": "Fluo Yellow", "hex": "#eeea50"},
    {"name": "Fluo Green", "hex": "#9dcd64"},
    {"name": "Mutation Green", "hex": "#296934"},
    {"name": "Scarlet Blood Red", "hex": "#b72a38"},
    {"name": "Heavy Skintone", "hex": "#aa7b62"},
    {"name": "Heavy Red", "hex": "#943238"},
    {"name": "Heavy Violet", "hex": "#4c2e65"},
    {"name": "Heavy Blue", "hex": "#29556d"},
    {"name": "Heavy Bluegrey", "hex": "#9ca7a7"},
    {"name": "Heavy Grey", "hex": "#626d54"},
    {"name": "Heavy Green", "hex": "#566840"},
    {"name": "Heavy Blackgreen", "hex": "#18433d"},
    {"name": "Heavy Warmgrey", "hex": "#939066"},
    {"name": "Heavy Khaki", "hex": "#9d965d"},
    {"name": "Heavy Ochre", "hex": "#a87536"},
    {"name": "Heavy Goldbrown", "hex": "#ba8636"},
    {"name": "Heavy Orange", "hex": "#ee5527"},
    {"name": "Heavy Brown", "hex": "#705d41"},
    {"name": "Heavy Sienna", "hex": "#744642"},
    {"name": "Heavy Charcoal", "hex": "#1c2e2e"},
]


class VallejoStaticScraper(BaseScraper):
    """Vallejo scraper using embedded static data."""

    BRAND = "vallejo"

    def fetch_paints(self) -> list[PaintData]:
        """Return Vallejo paints from static data."""
        paints = []
        index = 1

        for entry in VALLEJO_GAME_COLOR_DATA:
            name = entry['name']
            paint_type = self._classify_type(name, "Game Color")

            paint = PaintData(
                id=self._generate_id(index),
                brand=self.BRAND,
                line="Game Color",
                type=paint_type,
                name_en=name,
                name_ko="",
                hex=entry['hex'],
                is_metallic='metal' in name.lower(),
                source_url="https://acrylicosvallejo.com/"
            )
            paints.append(paint)
            index += 1

        return paints


if __name__ == "__main__":
    scraper = VallejoStaticScraper()
    paints = scraper.fetch_paints()
    print(f"Fetched {len(paints)} Vallejo paints")
    for p in paints[:5]:
        print(f"  - {p.name_en}: {p.hex} ({p.type})")
