import { useTranslation } from 'react-i18next';
import type { Paint } from '../types';
import { getContrastColor } from '../utils/colorUtils';

interface PaintCardProps {
  paint: Paint;
  isInCompare: boolean;
  onToggleCompare: (paint: Paint) => void;
  onShowConversions: (paint: Paint) => void;
  compareDisabled?: boolean;
}

const brandColorClass: Record<string, string> = {
  citadel: 'bg-red-600',
  vallejo: 'bg-blue-600',
  'army-painter': 'bg-green-600',
  ak: 'bg-purple-600',
};

export function PaintCard({
  paint,
  isInCompare,
  onToggleCompare,
  onShowConversions,
  compareDisabled,
}: PaintCardProps) {
  const { t } = useTranslation();
  const displayName = paint.name_en;
  const secondaryName = paint.name_ko;

  const swatchStyle = paint.hex
    ? { backgroundColor: paint.hex, color: getContrastColor(paint.hex) }
    : { backgroundColor: '#e5e7eb' };

  return (
    <div className="bg-white rounded-lg shadow-sm border border-gray-200 overflow-hidden hover:shadow-md transition-shadow">
      {/* Color Swatch */}
      <div
        className="h-24 flex items-center justify-center text-xs font-medium"
        style={swatchStyle}
      >
        {paint.hex || t('card.noHex')}
      </div>

      {/* Info Section */}
      <div className="p-3">
        {/* Brand Badge */}
        <div className="flex items-center gap-2 mb-2">
          <span
            className={`px-2 py-0.5 rounded text-xs text-white ${brandColorClass[paint.brand]}`}
          >
            {t(`brand.${paint.brand}`)}
          </span>
          <span className="px-2 py-0.5 rounded text-xs bg-gray-100 text-gray-700">
            {t(`type.${paint.type}`)}
          </span>
        </div>

        {/* Name */}
        <h3 className="font-medium text-gray-900 text-sm leading-tight">
          {displayName}
        </h3>
        <p className="text-xs text-gray-500 mt-0.5">{secondaryName}</p>

        {/* Line */}
        <p className="text-xs text-gray-400 mt-1">{paint.line}</p>

        {/* Actions */}
        <div className="flex gap-2 mt-3">
          <button
            onClick={() => onToggleCompare(paint)}
            disabled={compareDisabled && !isInCompare}
            className={`flex-1 px-2 py-1.5 rounded text-xs font-medium transition-colors ${
              isInCompare
                ? 'bg-blue-600 text-white hover:bg-blue-700'
                : compareDisabled
                ? 'bg-gray-100 text-gray-400 cursor-not-allowed'
                : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
            }`}
          >
            {isInCompare ? t('card.removeFromCompare') : t('card.addToCompare')}
          </button>
          <button
            onClick={() => onShowConversions(paint)}
            className="px-2 py-1.5 rounded text-xs font-medium bg-gray-100 text-gray-700 hover:bg-gray-200 transition-colors"
          >
            {t('card.showConversions')}
          </button>
        </div>
      </div>
    </div>
  );
}
