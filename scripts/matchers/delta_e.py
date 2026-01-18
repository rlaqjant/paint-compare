"""Delta-E color matching engine using CIE2000 formula."""

import math
from dataclasses import dataclass
from typing import Optional


@dataclass
class ColorMatch:
    """Represents a color match between two paints."""
    source_id: str
    target_id: str
    target_brand: str
    delta_e: float
    confidence: float  # 1 - normalized delta_e

    def to_conversion_dict(self) -> dict:
        """Convert to conversion.json format."""
        return {
            "from_paint_id": self.source_id,
            "to_brand": self.target_brand,
            "to_paint_id": self.target_id,
            "confidence": round(self.confidence, 2),
            "source_url": "auto-generated"
        }


class DeltaEMatcher:
    """Color matching using Delta-E CIE2000."""

    # Delta-E 임계값
    THRESHOLD_EXCELLENT = 3.0   # 거의 구분 불가
    THRESHOLD_GOOD = 7.0       # 좋은 대체품
    THRESHOLD_ACCEPTABLE = 12.0  # 수용 가능

    def __init__(self, max_delta: float = 10.0):
        self.max_delta = max_delta

    def hex_to_rgb(self, hex_color: str) -> tuple[int, int, int]:
        """Convert hex color to RGB."""
        hex_color = hex_color.lstrip('#')
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

    def rgb_to_lab(self, r: int, g: int, b: int) -> tuple[float, float, float]:
        """Convert RGB to CIELAB color space."""
        # RGB to XYZ (sRGB D65)
        def gamma_correct(c):
            c = c / 255.0
            return pow((c + 0.055) / 1.055, 2.4) if c > 0.04045 else c / 12.92

        r_lin = gamma_correct(r)
        g_lin = gamma_correct(g)
        b_lin = gamma_correct(b)

        # sRGB to XYZ matrix
        x = r_lin * 0.4124564 + g_lin * 0.3575761 + b_lin * 0.1804375
        y = r_lin * 0.2126729 + g_lin * 0.7151522 + b_lin * 0.0721750
        z = r_lin * 0.0193339 + g_lin * 0.1191920 + b_lin * 0.9503041

        # Reference white D65
        xn, yn, zn = 0.95047, 1.00000, 1.08883

        # XYZ to LAB
        def f(t):
            return pow(t, 1/3) if t > 0.008856 else (7.787 * t) + (16 / 116)

        L = 116 * f(y / yn) - 16
        a = 500 * (f(x / xn) - f(y / yn))
        b_val = 200 * (f(y / yn) - f(z / zn))

        return (L, a, b_val)

    def delta_e_cie2000(self, lab1: tuple, lab2: tuple) -> float:
        """Calculate Delta-E using CIE2000 formula."""
        L1, a1, b1 = lab1
        L2, a2, b2 = lab2

        # 가중치 (기본값 1)
        kL, kC, kH = 1, 1, 1

        # Step 1: Calculate C'i, h'i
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

        # Step 2: Calculate ΔL', ΔC', ΔH'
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

        # Step 3: Calculate averages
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

        # Final calculation
        dE = math.sqrt(
            (dL_prime / (kL * SL))**2 +
            (dC_prime / (kC * SC))**2 +
            (dH_prime / (kH * SH))**2 +
            RT * (dC_prime / (kC * SC)) * (dH_prime / (kH * SH))
        )

        return dE

    def calculate_delta_e(self, hex1: str, hex2: str) -> float:
        """Calculate Delta-E between two hex colors."""
        if not hex1 or not hex2:
            return float('inf')

        rgb1 = self.hex_to_rgb(hex1)
        rgb2 = self.hex_to_rgb(hex2)
        lab1 = self.rgb_to_lab(*rgb1)
        lab2 = self.rgb_to_lab(*rgb2)

        return self.delta_e_cie2000(lab1, lab2)

    def find_matches(
        self,
        source_paints: list,
        target_paints: list,
        max_matches: int = 3
    ) -> list[ColorMatch]:
        """Find best color matches from source to target paints."""
        all_matches = []

        for source in source_paints:
            if not source.hex:
                continue

            candidates = []
            for target in target_paints:
                if not target.hex:
                    continue

                delta = self.calculate_delta_e(source.hex, target.hex)
                if delta <= self.max_delta:
                    # confidence: 0에 가까울수록 1, max_delta에 가까울수록 0
                    confidence = max(0, 1 - (delta / self.max_delta))
                    candidates.append(ColorMatch(
                        source_id=source.id,
                        target_id=target.id,
                        target_brand=target.brand,
                        delta_e=round(delta, 2),
                        confidence=confidence
                    ))

            # 가장 좋은 매치 선택
            candidates.sort(key=lambda x: x.delta_e)
            all_matches.extend(candidates[:max_matches])

        return all_matches

    def classify_match(self, delta_e: float) -> str:
        """Classify match quality based on Delta-E."""
        if delta_e <= self.THRESHOLD_EXCELLENT:
            return "excellent"  # 거의 동일
        elif delta_e <= self.THRESHOLD_GOOD:
            return "good"  # 좋은 대체
        elif delta_e <= self.THRESHOLD_ACCEPTABLE:
            return "acceptable"  # 수용 가능
        else:
            return "poor"  # 추천하지 않음


if __name__ == "__main__":
    matcher = DeltaEMatcher()

    # 테스트: Abaddon Black vs 다른 검정색들
    test_colors = [
        ("#231f20", "#000000"),  # Abaddon Black vs Pure Black
        ("#231f20", "#1a1a1a"),  # vs Dark Grey
        ("#ff0000", "#cc0000"),  # Red comparison
    ]

    for hex1, hex2 in test_colors:
        delta = matcher.calculate_delta_e(hex1, hex2)
        quality = matcher.classify_match(delta)
        print(f"{hex1} vs {hex2}: ΔE = {delta:.2f} ({quality})")
