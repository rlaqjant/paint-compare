"""Army Painter paint scraper using redgrimm paint-conversion data."""

from .base import BaseScraper, PaintData


# Army Painter Warpaints 정적 데이터 (redgrimm에서 추출)
ARMY_PAINTER_DATA = [
    {"name": "Matt Black", "hex": "#231f20"},
    {"name": "Matt White", "hex": "#ffffff"},
    {"name": "Pure Red", "hex": "#cf2127"},
    {"name": "Dragon Red", "hex": "#9a1b1e"},
    {"name": "Lava Orange", "hex": "#e65525"},
    {"name": "Daemonic Yellow", "hex": "#fada06"},
    {"name": "Necrotic Flesh", "hex": "#bfc292"},
    {"name": "Goblin Green", "hex": "#348941"},
    {"name": "Army Green", "hex": "#6e7645"},
    {"name": "Greenskin", "hex": "#136232"},
    {"name": "Angel Green", "hex": "#0c391d"},
    {"name": "Electric Blue", "hex": "#508cbe"},
    {"name": "Crystal Blue", "hex": "#0083c2"},
    {"name": "Ultramarine Blue", "hex": "#0f4e85"},
    {"name": "Deep Blue", "hex": "#083251"},
    {"name": "Ash Grey", "hex": "#a2a5a4"},
    {"name": "Uniform Grey", "hex": "#5e6a73"},
    {"name": "Wolf Grey", "hex": "#5b8093"},
    {"name": "Monster Brown", "hex": "#855c2a"},
    {"name": "Desert Yellow", "hex": "#c7952c"},
    {"name": "Fur Brown", "hex": "#a14322"},
    {"name": "Leather Brown", "hex": "#764823"},
    {"name": "Oak Brown", "hex": "#432010"},
    {"name": "Skeleton Bone", "hex": "#d3c89d"},
    {"name": "Barbarian Flesh", "hex": "#e89c6c"},
    {"name": "Tanned Flesh", "hex": "#bc745e"},
    {"name": "Alien Purple", "hex": "#50317b"},
    {"name": "Hydra Turquoise", "hex": "#199ba3"},
    {"name": "Chaotic Red", "hex": "#6c1e10"},
    {"name": "Arid Earth", "hex": "#faecc3"},
    {"name": "Banshee Brown", "hex": "#c3b097"},
    {"name": "Basilisk Brown", "hex": "#cd8315"},
    {"name": "Brainmatter Beige", "hex": "#f1f0e0"},
    {"name": "Castle Grey", "hex": "#d5d4d0"},
    {"name": "Centaur Skin", "hex": "#deaba0"},
    {"name": "Combat Fatigues", "hex": "#878e5c"},
    {"name": "Commando Green", "hex": "#827b39"},
    {"name": "Corpse Pale", "hex": "#edccad"},
    {"name": "Crusted Sore", "hex": "#611624"},
    {"name": "Crypt Wraith", "hex": "#606050"},
    {"name": "Cultist Robe", "hex": "#756e60"},
    {"name": "Dark Sky", "hex": "#2b4b5f"},
    {"name": "Dirt Spatter", "hex": "#5e3827"},
    {"name": "Drake Tooth", "hex": "#cfcbb4"},
    {"name": "Dungeon Grey", "hex": "#686c71"},
    {"name": "Elemental Bolt", "hex": "#009a82"},
    {"name": "Elf Green", "hex": "#495122"},
    {"name": "Filthy Cape", "hex": "#7c7863"},
    {"name": "Dark Stone", "hex": "#605752"},
    {"name": "Fire Lizard", "hex": "#d67128"},
    {"name": "Fog Grey", "hex": "#6c8fac"},
    {"name": "Gorgon Hide", "hex": "#c7d2e4"},
    {"name": "Griffon Blue", "hex": "#215383"},
    {"name": "Hardened Carapace", "hex": "#4c473f"},
    {"name": "Hemp Rope", "hex": "#94763a"},
    {"name": "Ice Storm", "hex": "#639ec9"},
    {"name": "Jungle Green", "hex": "#88ac2e"},
    {"name": "Kobold Skin", "hex": "#c9a484"},
    {"name": "Kraken Skin", "hex": "#71c591"},
    {"name": "Mars Red", "hex": "#b73b37"},
    {"name": "Toxic Mist", "hex": "#39c0c5"},
    {"name": "Moon Dust", "hex": "#e8d468"},
    {"name": "Mouldy Clothes", "hex": "#447b3a"},
    {"name": "Mummy Robes", "hex": "#ebded5"},
    {"name": "Mythical Orange", "hex": "#e73d24"},
    {"name": "Necromancer Cloak", "hex": "#3c3d37"},
    {"name": "Grimoire Purple", "hex": "#805259"},
    {"name": "Oozing Purple", "hex": "#aa94b4"},
    {"name": "Phoenix Flames", "hex": "#faa61a"},
    {"name": "Pixie Pink", "hex": "#d47a83"},
    {"name": "Poisonous Cloud", "hex": "#cdde4a"},
    {"name": "Royal Cloak", "hex": "#15999c"},
    {"name": "Scaly Hide", "hex": "#859852"},
    {"name": "Warlock Purple", "hex": "#bb5b64"},
    {"name": "Voidshield Blue", "hex": "#2ca2d9"},
    {"name": "Snake Scales", "hex": "#8ab239"},
    {"name": "Spaceship Exterior", "hex": "#cdced0"},
    {"name": "Stone Golem", "hex": "#b9bab7"},
    {"name": "Sulphide Ochre", "hex": "#c68512"},
    {"name": "Troglodyte Blue", "hex": "#0889ba"},
    {"name": "Troll Claws", "hex": "#cb8b4e"},
    {"name": "Vampire Red", "hex": "#981d34"},
    {"name": "Venom Wyrm", "hex": "#6a653e"},
    {"name": "Viking Blue", "hex": "#00609a"},
    {"name": "Wasteland Soil", "hex": "#774b58"},
    {"name": "Werewolf Fur", "hex": "#785e4e"},
    {"name": "Witch Brew", "hex": "#92963e"},
    {"name": "Wizards Orb", "hex": "#00726a"},
    {"name": "Scar Tissue", "hex": "#ca8772"},
    {"name": "Field Grey", "hex": "#787c78"},
]


class ArmyPainterScraper(BaseScraper):
    """Scraper for Army Painter Warpaints."""

    BRAND = "army-painter"

    def fetch_paints(self) -> list[PaintData]:
        """Return Army Painter paints from static data."""
        paints = []
        index = 1

        for entry in ARMY_PAINTER_DATA:
            name = entry['name']
            paint_type = self._classify_type(name, "Warpaints")

            paint = PaintData(
                id=self._generate_id(index),
                brand=self.BRAND,
                line="Warpaints",
                type=paint_type,
                name_en=name,
                name_ko="",
                hex=entry['hex'],
                is_metallic='metal' in name.lower() or 'gold' in name.lower() or 'silver' in name.lower(),
                source_url="https://www.thearmypainter.com/"
            )
            paints.append(paint)
            index += 1

        return paints


if __name__ == "__main__":
    scraper = ArmyPainterScraper()
    paints = scraper.fetch_paints()
    print(f"Fetched {len(paints)} Army Painter paints")
    for p in paints[:5]:
        print(f"  - {p.name_en}: {p.hex} ({p.type})")
