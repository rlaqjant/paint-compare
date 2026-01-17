import type { Paint } from '../types';
import { PaintCard } from './PaintCard';

interface PaintGridProps {
  paints: Paint[];
  compareIds: Set<string>;
  onToggleCompare: (paint: Paint) => void;
  onShowConversions: (paint: Paint) => void;
  maxCompare: number;
}

export function PaintGrid({
  paints,
  compareIds,
  onToggleCompare,
  onShowConversions,
  maxCompare,
}: PaintGridProps) {
  const compareDisabled = compareIds.size >= maxCompare;

  return (
    <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 xl:grid-cols-6 gap-4">
      {paints.map((paint) => (
        <PaintCard
          key={paint.id}
          paint={paint}
          isInCompare={compareIds.has(paint.id)}
          onToggleCompare={onToggleCompare}
          onShowConversions={onShowConversions}
          compareDisabled={compareDisabled}
        />
      ))}
    </div>
  );
}
