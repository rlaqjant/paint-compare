#!/usr/bin/env python3
"""
Paint data collection and conversion pipeline.

Usage:
    python pipeline.py collect          # Collect all paint data
    python pipeline.py match            # Generate conversion mappings
    python pipeline.py all              # Run full pipeline
    python pipeline.py export           # Export to public/data/
"""

import json
import sys
from pathlib import Path
from datetime import datetime

from scrapers import CitadelScraper, ArmyPainterScraper, AKScraper
from scrapers.vallejo import VallejoStaticScraper
from matchers import DeltaEMatcher


# 출력 디렉토리
OUTPUT_DIR = Path(__file__).parent / "output"
PUBLIC_DATA_DIR = Path(__file__).parent.parent / "public" / "data"


def collect_paints() -> dict:
    """Collect paint data from all sources."""
    print("=" * 60)
    print("COLLECTING PAINT DATA")
    print("=" * 60)

    all_paints = {}

    # Citadel (source)
    print("\n[1/4] Fetching Citadel paints...")
    try:
        citadel = CitadelScraper()
        citadel_paints = citadel.fetch_paints()
        all_paints['citadel'] = citadel_paints
        print(f"  ✓ {len(citadel_paints)} paints collected")
    except Exception as e:
        print(f"  ✗ Error: {e}")
        all_paints['citadel'] = []

    # Vallejo (target)
    print("\n[2/4] Fetching Vallejo paints...")
    try:
        vallejo = VallejoStaticScraper()
        vallejo_paints = vallejo.fetch_paints()
        all_paints['vallejo'] = vallejo_paints
        print(f"  ✓ {len(vallejo_paints)} paints collected")
    except Exception as e:
        print(f"  ✗ Error: {e}")
        all_paints['vallejo'] = []

    # Army Painter (target)
    print("\n[3/4] Fetching Army Painter paints...")
    try:
        ap = ArmyPainterScraper()
        ap_paints = ap.fetch_paints()
        all_paints['army-painter'] = ap_paints
        print(f"  ✓ {len(ap_paints)} paints collected")
    except Exception as e:
        print(f"  ✗ Error: {e}")
        all_paints['army-painter'] = []

    # AK Interactive (target)
    print("\n[4/4] Fetching AK Interactive paints...")
    try:
        ak = AKScraper()
        ak_paints = ak.fetch_paints()
        all_paints['ak'] = ak_paints
        print(f"  ✓ {len(ak_paints)} paints collected")
    except Exception as e:
        print(f"  ✗ Error: {e}")
        all_paints['ak'] = []

    # 통계
    total = sum(len(p) for p in all_paints.values())
    print(f"\n{'='*60}")
    print(f"Total: {total} paints collected")

    return all_paints


def generate_conversions(all_paints: dict, max_delta: float = 10.0) -> list:
    """Generate conversion mappings using Delta-E matching."""
    print("\n" + "=" * 60)
    print("GENERATING CONVERSION MAPPINGS")
    print("=" * 60)

    matcher = DeltaEMatcher(max_delta=max_delta)
    all_conversions = []

    source_paints = all_paints.get('citadel', [])
    if not source_paints:
        print("  ✗ No Citadel paints to match from")
        return []

    target_brands = ['vallejo', 'army-painter', 'ak']

    for brand in target_brands:
        target_paints = all_paints.get(brand, [])
        if not target_paints:
            print(f"  ⚠ No {brand} paints available, skipping")
            continue

        print(f"\n[Citadel → {brand}]")
        matches = matcher.find_matches(
            source_paints,
            target_paints,
            max_matches=1  # 브랜드당 최고 매치 1개
        )

        # 품질별 통계
        excellent = sum(1 for m in matches if m.delta_e <= 3)
        good = sum(1 for m in matches if 3 < m.delta_e <= 7)
        acceptable = sum(1 for m in matches if 7 < m.delta_e <= 10)

        print(f"  ✓ {len(matches)} matches found")
        print(f"    - Excellent (ΔE ≤ 3): {excellent}")
        print(f"    - Good (ΔE ≤ 7): {good}")
        print(f"    - Acceptable (ΔE ≤ 10): {acceptable}")

        all_conversions.extend(matches)

    print(f"\n{'='*60}")
    print(f"Total: {len(all_conversions)} conversion mappings generated")

    return all_conversions


def save_output(all_paints: dict, conversions: list):
    """Save collected data to output directory."""
    print("\n" + "=" * 60)
    print("SAVING OUTPUT FILES")
    print("=" * 60)

    OUTPUT_DIR.mkdir(exist_ok=True)

    # paints.json 생성
    paints_list = []
    for brand, paints in all_paints.items():
        for p in paints:
            paints_list.append(p.to_dict())

    paints_file = OUTPUT_DIR / "paints.json"
    with open(paints_file, 'w', encoding='utf-8') as f:
        json.dump(paints_list, f, indent=2, ensure_ascii=False)
    print(f"  ✓ {paints_file} ({len(paints_list)} entries)")

    # conversions.json 생성
    conversions_list = [c.to_conversion_dict() for c in conversions]
    conversions_file = OUTPUT_DIR / "conversions.json"
    with open(conversions_file, 'w', encoding='utf-8') as f:
        json.dump(conversions_list, f, indent=2, ensure_ascii=False)
    print(f"  ✓ {conversions_file} ({len(conversions_list)} entries)")

    # 메타데이터
    meta = {
        "generated_at": datetime.now().isoformat(),
        "paint_counts": {brand: len(paints) for brand, paints in all_paints.items()},
        "conversion_count": len(conversions),
        "max_delta_e": 10.0
    }
    meta_file = OUTPUT_DIR / "metadata.json"
    with open(meta_file, 'w', encoding='utf-8') as f:
        json.dump(meta, f, indent=2)
    print(f"  ✓ {meta_file}")


def export_to_public():
    """Copy output files to public/data/ directory."""
    print("\n" + "=" * 60)
    print("EXPORTING TO PUBLIC DIRECTORY")
    print("=" * 60)

    if not OUTPUT_DIR.exists():
        print("  ✗ Output directory not found. Run 'collect' and 'match' first.")
        return

    PUBLIC_DATA_DIR.mkdir(parents=True, exist_ok=True)

    for filename in ['paints.json', 'conversions.json']:
        src = OUTPUT_DIR / filename
        dst = PUBLIC_DATA_DIR / filename

        if src.exists():
            # 백업 기존 파일
            if dst.exists():
                backup = dst.with_suffix('.json.bak')
                dst.rename(backup)
                print(f"  → Backed up existing {filename}")

            # 복사
            import shutil
            shutil.copy(src, dst)
            print(f"  ✓ Exported {filename}")
        else:
            print(f"  ⚠ {filename} not found in output")


def print_usage():
    """Print usage information."""
    print(__doc__)
    print("\nExamples:")
    print("  python pipeline.py collect    # Collect paint data only")
    print("  python pipeline.py match      # Generate conversions (requires collect first)")
    print("  python pipeline.py all        # Run full pipeline")
    print("  python pipeline.py export     # Export to public/data/")


def main():
    if len(sys.argv) < 2:
        print_usage()
        return

    command = sys.argv[1].lower()

    if command == 'collect':
        all_paints = collect_paints()
        save_output(all_paints, [])

    elif command == 'match':
        # Load existing paints
        paints_file = OUTPUT_DIR / "paints.json"
        if not paints_file.exists():
            print("Error: Run 'collect' first to gather paint data")
            return

        with open(paints_file) as f:
            paints_list = json.load(f)

        # Reconstruct paint objects (simplified)
        from scrapers.base import PaintData
        all_paints = {}
        for p in paints_list:
            brand = p['brand']
            if brand not in all_paints:
                all_paints[brand] = []
            paint = PaintData(
                id=p['id'],
                brand=p['brand'],
                line=p['line'],
                type=p['type'],
                name_en=p['name_en'],
                name_ko=p['name_ko'],
                hex=p['hex'],
                source_url=p.get('source_url', '')
            )
            all_paints[brand].append(paint)

        conversions = generate_conversions(all_paints)
        save_output(all_paints, conversions)

    elif command == 'all':
        all_paints = collect_paints()
        conversions = generate_conversions(all_paints)
        save_output(all_paints, conversions)

    elif command == 'export':
        export_to_public()

    else:
        print(f"Unknown command: {command}")
        print_usage()


if __name__ == "__main__":
    main()
