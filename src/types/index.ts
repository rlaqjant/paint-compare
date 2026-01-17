export type Brand = 'citadel' | 'vallejo' | 'army-painter' | 'ak';

export type PaintType =
  | 'base'
  | 'layer'
  | 'shade'
  | 'contrast'
  | 'technical'
  | 'dry'
  | 'air'
  | 'metallic'
  | 'wash'
  | 'ink'
  | 'effect';

export interface Paint {
  id: string;
  brand: Brand;
  line: string;
  type: PaintType;
  name_ko: string;
  name_en: string;
  hex: string | null;
  swatch_confidence: number;
  source_url: string;
}

export interface Conversion {
  from_paint_id: string;
  to_brand: Brand;
  to_paint_id: string;
  confidence: number;
  source_url: string;
}

export interface PaintWithDelta extends Paint {
  deltaE?: number;
}

export interface ComparisonItem {
  paint: Paint;
  addedAt: number;
}

export const BRAND_NAMES: Record<Brand, { ko: string; en: string }> = {
  citadel: { ko: '시타델', en: 'Citadel' },
  vallejo: { ko: '발레호 게임 컬러', en: 'Vallejo Game Color' },
  'army-painter': { ko: '아미 페인터 파나틱', en: 'Army Painter Fanatic' },
  ak: { ko: 'AK 3세대', en: 'AK 3rd Gen' },
};

export const PAINT_TYPE_NAMES: Record<PaintType, { ko: string; en: string }> = {
  base: { ko: '베이스', en: 'Base' },
  layer: { ko: '레이어', en: 'Layer' },
  shade: { ko: '셰이드', en: 'Shade' },
  contrast: { ko: '콘트라스트', en: 'Contrast' },
  technical: { ko: '테크니컬', en: 'Technical' },
  dry: { ko: '드라이', en: 'Dry' },
  air: { ko: '에어', en: 'Air' },
  metallic: { ko: '메탈릭', en: 'Metallic' },
  wash: { ko: '워시', en: 'Wash' },
  ink: { ko: '잉크', en: 'Ink' },
  effect: { ko: '이펙트', en: 'Effect' },
};
