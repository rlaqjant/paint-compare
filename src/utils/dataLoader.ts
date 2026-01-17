import type { Paint, Conversion } from '../types';

let paintsCache: Paint[] | null = null;
let conversionsCache: Conversion[] | null = null;

export async function loadPaints(): Promise<Paint[]> {
  if (paintsCache) return paintsCache;

  const response = await fetch('/data/paints.json');
  paintsCache = await response.json();
  return paintsCache!;
}

export async function loadConversions(): Promise<Conversion[]> {
  if (conversionsCache) return conversionsCache;

  const response = await fetch('/data/conversions.json');
  conversionsCache = await response.json();
  return conversionsCache!;
}

export function getPaintById(paints: Paint[], id: string): Paint | undefined {
  return paints.find((p) => p.id === id);
}

export function getConversionsForPaint(
  conversions: Conversion[],
  paintId: string
): Conversion[] {
  return conversions.filter((c) => c.from_paint_id === paintId);
}

export function getUniqueBrands(paints: Paint[]): string[] {
  return [...new Set(paints.map((p) => p.brand))];
}

export function getUniqueLines(paints: Paint[]): string[] {
  return [...new Set(paints.map((p) => p.line))];
}

export function getUniqueTypes(paints: Paint[]): string[] {
  return [...new Set(paints.map((p) => p.type))];
}
