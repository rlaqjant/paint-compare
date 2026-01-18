#!/usr/bin/env python3
"""
Standalone paint data pipeline (no external dependencies).
Uses embedded static data for all paint information.

Usage:
    python pipeline_standalone.py           # Run full pipeline
    python pipeline_standalone.py --export  # Also export to public/data/
"""

import json
import math
import sys
from pathlib import Path
from datetime import datetime
from dataclasses import dataclass
from typing import Optional


# ============================================================================
# DATA CLASSES
# ============================================================================

@dataclass
class PaintData:
    """Paint data structure."""
    id: str
    brand: str
    line: str
    type: str
    name_en: str
    name_ko: str
    hex: Optional[str]
    swatch_confidence: float = 0.7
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
            "swatch_confidence": self.swatch_confidence,
            "source_url": self.source_url
        }


@dataclass
class ColorMatch:
    """Color match between paints."""
    source_id: str
    target_id: str
    target_brand: str
    delta_e: float
    confidence: float


# ============================================================================
# STATIC PAINT DATA
# ============================================================================

# Citadel Paints (Games Workshop) - Source data
CITADEL_PAINTS = [
    # Base Paints
    {"name": "Abaddon Black", "hex": "#231f20", "type": "Base"},
    {"name": "Averland Sunset", "hex": "#fdb825", "type": "Base"},
    {"name": "Balthasar Gold", "hex": "#a47552", "type": "Base"},
    {"name": "Bugman's Glow", "hex": "#834f44", "type": "Base"},
    {"name": "Caledor Sky", "hex": "#366699", "type": "Base"},
    {"name": "Caliban Green", "hex": "#00401a", "type": "Base"},
    {"name": "Castellan Green", "hex": "#264715", "type": "Base"},
    {"name": "Celestra Grey", "hex": "#8f9b9e", "type": "Base"},
    {"name": "Ceramite White", "hex": "#ffffff", "type": "Base"},
    {"name": "Corvus Black", "hex": "#171314", "type": "Base"},
    {"name": "Daemonette Hide", "hex": "#655f81", "type": "Base"},
    {"name": "Death Guard Green", "hex": "#6d6a4f", "type": "Base"},
    {"name": "Deathworld Forest", "hex": "#5c6730", "type": "Base"},
    {"name": "Dryad Bark", "hex": "#2b2a24", "type": "Base"},
    {"name": "Incubi Darkness", "hex": "#0b474a", "type": "Base"},
    {"name": "Jokaero Orange", "hex": "#ed3b12", "type": "Base"},
    {"name": "Kantor Blue", "hex": "#02134e", "type": "Base"},
    {"name": "Khorne Red", "hex": "#6a0001", "type": "Base"},
    {"name": "Leadbelcher", "hex": "#888d8f", "type": "Base"},
    {"name": "Macragge Blue", "hex": "#0f3d7c", "type": "Base"},
    {"name": "Mechanicus Standard Grey", "hex": "#39484a", "type": "Base"},
    {"name": "Mephiston Red", "hex": "#9a1115", "type": "Base"},
    {"name": "Mournfang Brown", "hex": "#490f06", "type": "Base"},
    {"name": "Naggaroth Night", "hex": "#3b2b50", "type": "Base"},
    {"name": "Phoenician Purple", "hex": "#440052", "type": "Base"},
    {"name": "Rakarth Flesh", "hex": "#9d998d", "type": "Base"},
    {"name": "Ratskin Flesh", "hex": "#a6634a", "type": "Base"},
    {"name": "Retributor Armour", "hex": "#c39e60", "type": "Base"},
    {"name": "Rhinox Hide", "hex": "#462f30", "type": "Base"},
    {"name": "Screamer Pink", "hex": "#7b0043", "type": "Base"},
    {"name": "Screaming Bell", "hex": "#be5b38", "type": "Base"},
    {"name": "Steel Legion Drab", "hex": "#584e3e", "type": "Base"},
    {"name": "Stegadon Scale Green", "hex": "#074863", "type": "Base"},
    {"name": "The Fang", "hex": "#405b71", "type": "Base"},
    {"name": "Thousand Sons Blue", "hex": "#00506f", "type": "Base"},
    {"name": "Waaagh! Flesh", "hex": "#0b3b27", "type": "Base"},
    {"name": "Warplock Bronze", "hex": "#4d3629", "type": "Base"},
    {"name": "XV-88", "hex": "#6c4811", "type": "Base"},
    {"name": "Zandri Dust", "hex": "#988e56", "type": "Base"},
    # Layer Paints
    {"name": "Administratum Grey", "hex": "#939c94", "type": "Layer"},
    {"name": "Ahriman Blue", "hex": "#00708a", "type": "Layer"},
    {"name": "Alaitoc Blue", "hex": "#2c5a9c", "type": "Layer"},
    {"name": "Altdorf Guard Blue", "hex": "#1f3f78", "type": "Layer"},
    {"name": "Auric Armour Gold", "hex": "#c69836", "type": "Layer"},
    {"name": "Baharroth Blue", "hex": "#51c8e8", "type": "Layer"},
    {"name": "Balor Brown", "hex": "#875519", "type": "Layer"},
    {"name": "Baneblade Brown", "hex": "#8f7c68", "type": "Layer"},
    {"name": "Bestigor Flesh", "hex": "#d08951", "type": "Layer"},
    {"name": "Brass Scorpion", "hex": "#a56335", "type": "Layer"},
    {"name": "Cadian Fleshtone", "hex": "#c47652", "type": "Layer"},
    {"name": "Calgar Blue", "hex": "#2a497f", "type": "Layer"},
    {"name": "Dark Reaper", "hex": "#354b54", "type": "Layer"},
    {"name": "Dawnstone", "hex": "#697068", "type": "Layer"},
    {"name": "Deathclaw Brown", "hex": "#af634f", "type": "Layer"},
    {"name": "Doombull Brown", "hex": "#570003", "type": "Layer"},
    {"name": "Dorn Yellow", "hex": "#fff55a", "type": "Layer"},
    {"name": "Elysian Green", "hex": "#6d8e44", "type": "Layer"},
    {"name": "Emperor's Children", "hex": "#b74073", "type": "Layer"},
    {"name": "Eshin Grey", "hex": "#484b4e", "type": "Layer"},
    {"name": "Evil Sunz Scarlet", "hex": "#c01411", "type": "Layer"},
    {"name": "Fenrisian Grey", "hex": "#6d94b3", "type": "Layer"},
    {"name": "Fire Dragon Bright", "hex": "#f4874e", "type": "Layer"},
    {"name": "Flash Gitz Yellow", "hex": "#fff300", "type": "Layer"},
    {"name": "Flayed One Flesh", "hex": "#edc483", "type": "Layer"},
    {"name": "Fulgrim Pink", "hex": "#f3abca", "type": "Layer"},
    {"name": "Gauss Blaster Green", "hex": "#7fc1a2", "type": "Layer"},
    {"name": "Gehenna's Gold", "hex": "#9a6844", "type": "Layer"},
    {"name": "Genestealer Purple", "hex": "#7658a5", "type": "Layer"},
    {"name": "Gorthor Brown", "hex": "#5f463f", "type": "Layer"},
    {"name": "Hashut Copper", "hex": "#7b3e24", "type": "Layer"},
    {"name": "Hoeth Blue", "hex": "#4c78af", "type": "Layer"},
    {"name": "Ironbreaker", "hex": "#a1a6a9", "type": "Layer"},
    {"name": "Kabalite Green", "hex": "#008962", "type": "Layer"},
    {"name": "Karak Stone", "hex": "#b6946f", "type": "Layer"},
    {"name": "Kislev Flesh", "hex": "#d6a875", "type": "Layer"},
    {"name": "Knight-Questor Flesh", "hex": "#9e6b4d", "type": "Layer"},
    {"name": "Krieg Khaki", "hex": "#bebb7b", "type": "Layer"},
    {"name": "Liberator Gold", "hex": "#c4a062", "type": "Layer"},
    {"name": "Loren Forest", "hex": "#486b29", "type": "Layer"},
    {"name": "Lothern Blue", "hex": "#2c9bcc", "type": "Layer"},
    {"name": "Moot Green", "hex": "#3daf44", "type": "Layer"},
    {"name": "Nurgling Green", "hex": "#7e975e", "type": "Layer"},
    {"name": "Ogryn Camo", "hex": "#96a648", "type": "Layer"},
    {"name": "Pallid Wych Flesh", "hex": "#cdc8c1", "type": "Layer"},
    {"name": "Pink Horror", "hex": "#8b2457", "type": "Layer"},
    {"name": "Runefang Steel", "hex": "#c3cece", "type": "Layer"},
    {"name": "Runelord Brass", "hex": "#aa7954", "type": "Layer"},
    {"name": "Screaming Skull", "hex": "#b9c099", "type": "Layer"},
    {"name": "Skarsnik Green", "hex": "#588f6b", "type": "Layer"},
    {"name": "Skavenblight Dinge", "hex": "#45413b", "type": "Layer"},
    {"name": "Skrag Brown", "hex": "#8b4119", "type": "Layer"},
    {"name": "Skullcrusher Brass", "hex": "#a05c2c", "type": "Layer"},
    {"name": "Slaanesh Grey", "hex": "#8c8099", "type": "Layer"},
    {"name": "Sotek Green", "hex": "#0a6a69", "type": "Layer"},
    {"name": "Sons of Horus Green", "hex": "#00545d", "type": "Layer"},
    {"name": "Squig Orange", "hex": "#a84b12", "type": "Layer"},
    {"name": "Stormhost Silver", "hex": "#bcc4c6", "type": "Layer"},
    {"name": "Stormvermin Fur", "hex": "#726b62", "type": "Layer"},
    {"name": "Straken Green", "hex": "#597f1c", "type": "Layer"},
    {"name": "Sycorax Bronze", "hex": "#c1a67a", "type": "Layer"},
    {"name": "Sybarite Green", "hex": "#17a166", "type": "Layer"},
    {"name": "Tallarn Sand", "hex": "#a07409", "type": "Layer"},
    {"name": "Tau Light Ochre", "hex": "#bb8b3e", "type": "Layer"},
    {"name": "Teclis Blue", "hex": "#2f7fbe", "type": "Layer"},
    {"name": "Temple Guard Blue", "hex": "#239489", "type": "Layer"},
    {"name": "Thunderhawk Blue", "hex": "#417074", "type": "Layer"},
    {"name": "Troll Slayer Orange", "hex": "#f16c23", "type": "Layer"},
    {"name": "Tuskgor Fur", "hex": "#863231", "type": "Layer"},
    {"name": "Ulthuan Grey", "hex": "#c4ddd5", "type": "Layer"},
    {"name": "Ungor Flesh", "hex": "#d1a560", "type": "Layer"},
    {"name": "Ushabti Bone", "hex": "#aba173", "type": "Layer"},
    {"name": "Warboss Green", "hex": "#317e57", "type": "Layer"},
    {"name": "Warpfiend Grey", "hex": "#66656e", "type": "Layer"},
    {"name": "Warpstone Glow", "hex": "#0f702a", "type": "Layer"},
    {"name": "Wazdakka Red", "hex": "#880001", "type": "Layer"},
    {"name": "White Scar", "hex": "#f6f3e1", "type": "Layer"},
    {"name": "Wild Rider Red", "hex": "#e82e1b", "type": "Layer"},
    {"name": "Xereus Purple", "hex": "#4a1f5d", "type": "Layer"},
    {"name": "Yriel Yellow", "hex": "#ffd900", "type": "Layer"},
    {"name": "Zamesi Desert", "hex": "#d99b3c", "type": "Layer"},
    # Shade Paints
    {"name": "Agrax Earthshade", "hex": "#35291f", "type": "Shade"},
    {"name": "Biel-Tan Green", "hex": "#13231b", "type": "Shade"},
    {"name": "Carroburg Crimson", "hex": "#350c14", "type": "Shade"},
    {"name": "Casandora Yellow", "hex": "#f4b33f", "type": "Shade"},
    {"name": "Coelia Greenshade", "hex": "#0d3938", "type": "Shade"},
    {"name": "Drakenhof Nightshade", "hex": "#0e1f34", "type": "Shade"},
    {"name": "Druchii Violet", "hex": "#2a1d3b", "type": "Shade"},
    {"name": "Fuegan Orange", "hex": "#c0500c", "type": "Shade"},
    {"name": "Nuln Oil", "hex": "#101010", "type": "Shade"},
    {"name": "Reikland Fleshshade", "hex": "#ca6c4d", "type": "Shade"},
    {"name": "Seraphim Sepia", "hex": "#d7824b", "type": "Shade"},
    {"name": "Soulblight Grey", "hex": "#2f2f2f", "type": "Shade"},
    {"name": "Athonian Camoshade", "hex": "#3f4f3a", "type": "Shade"},
]

# Vallejo Game Color
VALLEJO_PAINTS = [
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
    {"name": "Scarlet Blood", "hex": "#b72a38"},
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

# Army Painter Warpaints
ARMY_PAINTER_PAINTS = [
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
    {"name": "Fog Grey", "hex": "#6c8fac"},
    {"name": "Gorgon Hide", "hex": "#c7d2e4"},
    {"name": "Griffon Blue", "hex": "#215383"},
    {"name": "Hemp Rope", "hex": "#94763a"},
    {"name": "Ice Storm", "hex": "#639ec9"},
    {"name": "Jungle Green", "hex": "#88ac2e"},
    {"name": "Kobold Skin", "hex": "#c9a484"},
    {"name": "Kraken Skin", "hex": "#71c591"},
    {"name": "Mars Red", "hex": "#b73b37"},
    {"name": "Moon Dust", "hex": "#e8d468"},
    {"name": "Mouldy Clothes", "hex": "#447b3a"},
    {"name": "Mummy Robes", "hex": "#ebded5"},
    {"name": "Mythical Orange", "hex": "#e73d24"},
    {"name": "Necromancer Cloak", "hex": "#3c3d37"},
    {"name": "Phoenix Flames", "hex": "#faa61a"},
    {"name": "Pixie Pink", "hex": "#d47a83"},
    {"name": "Poisonous Cloud", "hex": "#cdde4a"},
    {"name": "Royal Cloak", "hex": "#15999c"},
    {"name": "Scaly Hide", "hex": "#859852"},
    {"name": "Voidshield Blue", "hex": "#2ca2d9"},
    {"name": "Snake Scales", "hex": "#8ab239"},
    {"name": "Spaceship Exterior", "hex": "#cdced0"},
    {"name": "Stone Golem", "hex": "#b9bab7"},
    {"name": "Sulphide Ochre", "hex": "#c68512"},
    {"name": "Troll Claws", "hex": "#cb8b4e"},
    {"name": "Vampire Red", "hex": "#981d34"},
    {"name": "Venom Wyrm", "hex": "#6a653e"},
    {"name": "Viking Blue", "hex": "#00609a"},
    {"name": "Werewolf Fur", "hex": "#785e4e"},
    {"name": "Scar Tissue", "hex": "#ca8772"},
    {"name": "Field Grey", "hex": "#787c78"},
]

# AK Interactive 3rd Gen (기본 색상만)
AK_PAINTS = [
    {"code": "AK11001", "name": "White", "hex": "#ffffff"},
    {"code": "AK11002", "name": "Black", "hex": "#000000"},
    {"code": "AK11003", "name": "Grey", "hex": "#808080"},
    {"code": "AK11004", "name": "Dark Grey", "hex": "#4a4a4a"},
    {"code": "AK11005", "name": "Light Grey", "hex": "#b0b0b0"},
    {"code": "AK11007", "name": "Pure Red", "hex": "#ff0000"},
    {"code": "AK11008", "name": "Carmine Red", "hex": "#960018"},
    {"code": "AK11009", "name": "Blood Red", "hex": "#880000"},
    {"code": "AK11012", "name": "Orange", "hex": "#ff8000"},
    {"code": "AK11015", "name": "Yellow", "hex": "#ffff00"},
    {"code": "AK11018", "name": "Cream White", "hex": "#fffdd0"},
    {"code": "AK11020", "name": "Desert Sand", "hex": "#c2b280"},
    {"code": "AK11023", "name": "Earth Brown", "hex": "#7b5544"},
    {"code": "AK11024", "name": "Dark Earth", "hex": "#5c4033"},
    {"code": "AK11027", "name": "Leather Brown", "hex": "#8b4513"},
    {"code": "AK11028", "name": "Flesh", "hex": "#ffcba4"},
    {"code": "AK11032", "name": "Lime Green", "hex": "#32cd32"},
    {"code": "AK11034", "name": "Medium Green", "hex": "#3cb371"},
    {"code": "AK11035", "name": "Dark Green", "hex": "#006400"},
    {"code": "AK11036", "name": "Olive Green", "hex": "#556b2f"},
    {"code": "AK11041", "name": "Turquoise", "hex": "#40e0d0"},
    {"code": "AK11043", "name": "Sky Blue", "hex": "#87ceeb"},
    {"code": "AK11045", "name": "Medium Blue", "hex": "#0000cd"},
    {"code": "AK11046", "name": "Deep Blue", "hex": "#00008b"},
    {"code": "AK11047", "name": "Ultramarine", "hex": "#3f00ff"},
    {"code": "AK11050", "name": "Navy Blue", "hex": "#000080"},
    {"code": "AK11051", "name": "Violet", "hex": "#8b00ff"},
    {"code": "AK11052", "name": "Purple", "hex": "#800080"},
    {"code": "AK11054", "name": "Pink", "hex": "#ffc0cb"},
]


# ============================================================================
# DELTA-E CIE2000 CALCULATION
# ============================================================================

def hex_to_rgb(hex_color: str) -> tuple:
    """Convert hex color to RGB."""
    hex_color = hex_color.lstrip('#')
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))


def rgb_to_lab(r: int, g: int, b: int) -> tuple:
    """Convert RGB to CIELAB color space."""
    def gamma_correct(c):
        c = c / 255.0
        return pow((c + 0.055) / 1.055, 2.4) if c > 0.04045 else c / 12.92

    r_lin = gamma_correct(r)
    g_lin = gamma_correct(g)
    b_lin = gamma_correct(b)

    x = r_lin * 0.4124564 + g_lin * 0.3575761 + b_lin * 0.1804375
    y = r_lin * 0.2126729 + g_lin * 0.7151522 + b_lin * 0.0721750
    z = r_lin * 0.0193339 + g_lin * 0.1191920 + b_lin * 0.9503041

    xn, yn, zn = 0.95047, 1.00000, 1.08883

    def f(t):
        return pow(t, 1/3) if t > 0.008856 else (7.787 * t) + (16 / 116)

    L = 116 * f(y / yn) - 16
    a = 500 * (f(x / xn) - f(y / yn))
    b_val = 200 * (f(y / yn) - f(z / zn))

    return (L, a, b_val)


def delta_e_cie2000(lab1: tuple, lab2: tuple) -> float:
    """Calculate Delta-E using CIE2000 formula."""
    L1, a1, b1 = lab1
    L2, a2, b2 = lab2

    kL, kC, kH = 1, 1, 1

    C1 = math.sqrt(a1**2 + b1**2)
    C2 = math.sqrt(a2**2 + b2**2)
    C_avg = (C1 + C2) / 2

    G = 0.5 * (1 - math.sqrt(C_avg**7 / (C_avg**7 + 25**7)))

    a1_prime = a1 * (1 + G)
    a2_prime = a2 * (1 + G)

    C1_prime = math.sqrt(a1_prime**2 + b1**2)
    C2_prime = math.sqrt(a2_prime**2 + b2**2)

    h1_prime = math.degrees(math.atan2(b1, a1_prime)) % 360
    h2_prime = math.degrees(math.atan2(b2, a2_prime)) % 360

    dL_prime = L2 - L1
    dC_prime = C2_prime - C1_prime

    if C1_prime * C2_prime == 0:
        dh_prime = 0
    elif abs(h2_prime - h1_prime) <= 180:
        dh_prime = h2_prime - h1_prime
    elif h2_prime - h1_prime > 180:
        dh_prime = h2_prime - h1_prime - 360
    else:
        dh_prime = h2_prime - h1_prime + 360

    dH_prime = 2 * math.sqrt(C1_prime * C2_prime) * math.sin(math.radians(dh_prime / 2))

    L_avg = (L1 + L2) / 2
    C_avg_prime = (C1_prime + C2_prime) / 2

    if C1_prime * C2_prime == 0:
        h_avg_prime = h1_prime + h2_prime
    elif abs(h1_prime - h2_prime) <= 180:
        h_avg_prime = (h1_prime + h2_prime) / 2
    elif h1_prime + h2_prime < 360:
        h_avg_prime = (h1_prime + h2_prime + 360) / 2
    else:
        h_avg_prime = (h1_prime + h2_prime - 360) / 2

    T = (1
         - 0.17 * math.cos(math.radians(h_avg_prime - 30))
         + 0.24 * math.cos(math.radians(2 * h_avg_prime))
         + 0.32 * math.cos(math.radians(3 * h_avg_prime + 6))
         - 0.20 * math.cos(math.radians(4 * h_avg_prime - 63)))

    dTheta = 30 * math.exp(-((h_avg_prime - 275) / 25)**2)
    RC = 2 * math.sqrt(C_avg_prime**7 / (C_avg_prime**7 + 25**7))
    SL = 1 + (0.015 * (L_avg - 50)**2) / math.sqrt(20 + (L_avg - 50)**2)
    SC = 1 + 0.045 * C_avg_prime
    SH = 1 + 0.015 * C_avg_prime * T
    RT = -math.sin(math.radians(2 * dTheta)) * RC

    dE = math.sqrt(
        (dL_prime / (kL * SL))**2 +
        (dC_prime / (kC * SC))**2 +
        (dH_prime / (kH * SH))**2 +
        RT * (dC_prime / (kC * SC)) * (dH_prime / (kH * SH))
    )

    return dE


def calculate_delta_e(hex1: str, hex2: str) -> float:
    """Calculate Delta-E between two hex colors."""
    rgb1 = hex_to_rgb(hex1)
    rgb2 = hex_to_rgb(hex2)
    lab1 = rgb_to_lab(*rgb1)
    lab2 = rgb_to_lab(*rgb2)
    return delta_e_cie2000(lab1, lab2)


# ============================================================================
# PIPELINE FUNCTIONS
# ============================================================================

def classify_type(name: str, line: str) -> str:
    """Classify paint type from name and line."""
    name_lower = name.lower()
    line_lower = line.lower()

    if any(w in name_lower or w in line_lower for w in ['shade', 'wash']):
        return 'wash'
    if any(w in name_lower or w in line_lower for w in ['contrast']):
        return 'contrast'
    if any(w in name_lower or w in line_lower for w in ['metal', 'gold', 'silver', 'copper', 'bronze', 'iron', 'steel']):
        return 'metallic'
    if any(w in name_lower or w in line_lower for w in ['technical', 'texture']):
        return 'technical'
    if any(w in name_lower or w in line_lower for w in ['dry']):
        return 'dry'
    if any(w in name_lower or w in line_lower for w in ['ink']):
        return 'ink'
    if 'layer' in line_lower:
        return 'layer'
    if 'base' in line_lower:
        return 'base'
    return 'base'


def build_paint_database() -> dict:
    """Build paint database from static data."""
    all_paints = {'citadel': [], 'vallejo': [], 'army-painter': [], 'ak': []}

    # Citadel
    for i, p in enumerate(CITADEL_PAINTS, 1):
        paint_type = classify_type(p['name'], p.get('type', 'Base'))
        all_paints['citadel'].append(PaintData(
            id=f"cit-{i:03d}",
            brand="citadel",
            line=p.get('type', 'Base'),
            type=paint_type,
            name_en=p['name'],
            name_ko="",
            hex=p['hex'],
            source_url="https://www.games-workshop.com/"
        ))

    # Vallejo
    for i, p in enumerate(VALLEJO_PAINTS, 1):
        paint_type = classify_type(p['name'], "Game Color")
        all_paints['vallejo'].append(PaintData(
            id=f"val-{i:03d}",
            brand="vallejo",
            line="Game Color",
            type=paint_type,
            name_en=p['name'],
            name_ko="",
            hex=p['hex'],
            source_url="https://acrylicosvallejo.com/"
        ))

    # Army Painter
    for i, p in enumerate(ARMY_PAINTER_PAINTS, 1):
        paint_type = classify_type(p['name'], "Warpaints")
        all_paints['army-painter'].append(PaintData(
            id=f"ap-{i:03d}",
            brand="army-painter",
            line="Warpaints",
            type=paint_type,
            name_en=p['name'],
            name_ko="",
            hex=p['hex'],
            source_url="https://www.thearmypainter.com/"
        ))

    # AK Interactive
    for i, p in enumerate(AK_PAINTS, 1):
        paint_type = classify_type(p['name'], "3rd Gen")
        all_paints['ak'].append(PaintData(
            id=f"ak-{i:03d}",
            brand="ak",
            line="3rd Gen",
            type=paint_type,
            name_en=f"{p['name']} ({p['code']})",
            name_ko="",
            hex=p['hex'],
            source_url="https://ak-interactive.com/"
        ))

    return all_paints


def find_conversions(all_paints: dict, max_delta: float = 10.0) -> list:
    """Find color conversions from Citadel to other brands."""
    conversions = []
    source_paints = all_paints['citadel']

    for target_brand in ['vallejo', 'army-painter', 'ak']:
        target_paints = all_paints[target_brand]

        for source in source_paints:
            if not source.hex:
                continue

            best_match = None
            best_delta = float('inf')

            for target in target_paints:
                if not target.hex:
                    continue

                delta = calculate_delta_e(source.hex, target.hex)

                if delta < best_delta and delta <= max_delta:
                    best_delta = delta
                    confidence = max(0, 1 - (delta / max_delta))
                    best_match = ColorMatch(
                        source_id=source.id,
                        target_id=target.id,
                        target_brand=target_brand,
                        delta_e=round(delta, 2),
                        confidence=round(confidence, 2)
                    )

            if best_match:
                conversions.append(best_match)

    return conversions


def run_pipeline(export: bool = False):
    """Run the full pipeline."""
    output_dir = Path(__file__).parent / "output"
    output_dir.mkdir(exist_ok=True)

    print("=" * 60)
    print("PAINT DATA COLLECTION PIPELINE")
    print("=" * 60)

    # Step 1: Build database
    print("\n[1/3] Building paint database...")
    all_paints = build_paint_database()

    for brand, paints in all_paints.items():
        print(f"  ✓ {brand}: {len(paints)} paints")

    total = sum(len(p) for p in all_paints.values())
    print(f"  Total: {total} paints")

    # Step 2: Generate conversions
    print("\n[2/3] Generating color conversions (Citadel → others)...")
    conversions = find_conversions(all_paints)

    # Statistics by brand
    for brand in ['vallejo', 'army-painter', 'ak']:
        brand_conv = [c for c in conversions if c.target_brand == brand]
        excellent = sum(1 for c in brand_conv if c.delta_e <= 3)
        good = sum(1 for c in brand_conv if 3 < c.delta_e <= 7)
        acceptable = sum(1 for c in brand_conv if c.delta_e > 7)
        print(f"  → {brand}: {len(brand_conv)} matches (excellent: {excellent}, good: {good}, acceptable: {acceptable})")

    print(f"  Total: {len(conversions)} conversion mappings")

    # Step 3: Save output
    print("\n[3/3] Saving output files...")

    # paints.json
    paints_list = []
    for brand, paints in all_paints.items():
        for p in paints:
            paints_list.append(p.to_dict())

    paints_file = output_dir / "paints.json"
    with open(paints_file, 'w', encoding='utf-8') as f:
        json.dump(paints_list, f, indent=2, ensure_ascii=False)
    print(f"  ✓ {paints_file}")

    # conversions.json
    conversions_list = [{
        "from_paint_id": c.source_id,
        "to_brand": c.target_brand,
        "to_paint_id": c.target_id,
        "confidence": c.confidence,
        "delta_e": c.delta_e,
        "source_url": "auto-generated (Delta-E CIE2000)"
    } for c in conversions]

    conversions_file = output_dir / "conversions.json"
    with open(conversions_file, 'w', encoding='utf-8') as f:
        json.dump(conversions_list, f, indent=2, ensure_ascii=False)
    print(f"  ✓ {conversions_file}")

    # metadata.json
    meta = {
        "generated_at": datetime.now().isoformat(),
        "paint_counts": {brand: len(paints) for brand, paints in all_paints.items()},
        "conversion_count": len(conversions),
        "max_delta_e": 10.0,
        "algorithm": "Delta-E CIE2000"
    }
    meta_file = output_dir / "metadata.json"
    with open(meta_file, 'w', encoding='utf-8') as f:
        json.dump(meta, f, indent=2)
    print(f"  ✓ {meta_file}")

    # Export to public/data if requested
    if export:
        print("\n[EXPORT] Copying to public/data/...")
        public_dir = Path(__file__).parent.parent / "public" / "data"
        public_dir.mkdir(parents=True, exist_ok=True)

        import shutil
        for filename in ['paints.json', 'conversions.json']:
            src = output_dir / filename
            dst = public_dir / filename
            if dst.exists():
                backup = dst.with_suffix('.json.bak')
                shutil.copy(dst, backup)
                print(f"  → Backed up {filename}")
            shutil.copy(src, dst)
            print(f"  ✓ Exported {filename}")

    print("\n" + "=" * 60)
    print("PIPELINE COMPLETE")
    print("=" * 60)


if __name__ == "__main__":
    export = "--export" in sys.argv
    run_pipeline(export=export)
