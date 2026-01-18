import { useTranslation } from 'react-i18next';
import type { Paint, Conversion, Brand } from '../types';
import { getContrastColor, calculateDeltaE, formatDeltaE, getDeltaELabel } from '../utils/colorUtils';

interface ConversionModalProps {
  paint: Paint;
  conversions: Conversion[];
  allPaints: Paint[];
  similarPaints: Array<{ paint: Paint; deltaE: number }>;
  onClose: () => void;
}

const brandColorClass: Record<string, string> = {
  citadel: 'bg-red-600',
  vallejo: 'bg-blue-600',
  'army-painter': 'bg-green-600',
  ak: 'bg-purple-600',
};

export function ConversionModal({
  paint,
  conversions,
  allPaints,
  similarPaints,
  onClose,
}: ConversionModalProps) {
  const { t, i18n } = useTranslation();
  const displayName = i18n.language === 'ko' && paint.name_ko ? paint.name_ko : paint.name_en;

  // Group conversions by target brand
  const conversionsByBrand = conversions.reduce((acc, conv) => {
    if (!acc[conv.to_brand]) {
      acc[conv.to_brand] = [];
    }
    acc[conv.to_brand].push(conv);
    return acc;
  }, {} as Record<Brand, Conversion[]>);

  const getPaintById = (id: string) => allPaints.find((p) => p.id === id);

  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-xl shadow-xl max-w-2xl w-full max-h-[80vh] overflow-hidden">
        {/* Header */}
        <div className="p-4 border-b border-gray-200">
          <div className="flex items-start justify-between">
            <div className="flex items-center gap-3">
              <div
                className="w-12 h-12 rounded-lg border border-gray-200 flex items-center justify-center text-xs"
                style={{
                  backgroundColor: paint.hex || '#e5e7eb',
                  color: paint.hex ? getContrastColor(paint.hex) : '#000',
                }}
              >
                {paint.hex ? paint.hex : 'N/A'}
              </div>
              <div>
                <h2 className="text-lg font-semibold text-gray-900">
                  {displayName}
                </h2>
                <p className="text-sm text-gray-500">
                  {t(`brand.${paint.brand}`)} · {paint.line}
                </p>
              </div>
            </div>
            <button
              onClick={onClose}
              className="p-2 text-gray-400 hover:text-gray-600 hover:bg-gray-100 rounded-lg"
            >
              <svg
                className="w-5 h-5"
                fill="none"
                viewBox="0 0 24 24"
                stroke="currentColor"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M6 18L18 6M6 6l12 12"
                />
              </svg>
            </button>
          </div>
        </div>

        {/* Content */}
        <div className="p-4 overflow-y-auto max-h-[60vh]">
          {/* Official Conversions */}
          {conversions.length > 0 && (
            <div className="mb-6">
              <h3 className="text-md font-semibold text-gray-900 mb-3">
                {t('conversion.title')}
              </h3>

              {Object.entries(conversionsByBrand).map(([brand, convs]) => (
                <div key={brand} className="mb-4">
                  <div
                    className={`inline-block px-2 py-1 rounded text-xs text-white mb-2 ${brandColorClass[brand]}`}
                  >
                    {t(`brand.${brand}`)}
                  </div>
                  <div className="space-y-2">
                    {convs.map((conv) => {
                      const targetPaint = getPaintById(conv.to_paint_id);
                      if (!targetPaint) return null;

                      const deltaE =
                        paint.hex && targetPaint.hex
                          ? calculateDeltaE(paint.hex, targetPaint.hex)
                          : null;

                      return (
                        <div
                          key={conv.to_paint_id}
                          className="flex items-center gap-3 p-2 bg-gray-50 rounded-lg"
                        >
                          <div
                            className="w-10 h-10 rounded border border-gray-200 flex-shrink-0"
                            style={{
                              backgroundColor: targetPaint.hex || '#e5e7eb',
                            }}
                          />
                          <div className="flex-1 min-w-0">
                            <p className="text-sm font-medium text-gray-900 truncate">
                              {i18n.language === 'ko' && targetPaint.name_ko
                                ? targetPaint.name_ko
                                : targetPaint.name_en}
                            </p>
                            <p className="text-xs text-gray-500">
                              {targetPaint.line}
                            </p>
                          </div>
                          <div className="text-right flex-shrink-0">
                            <p className="text-xs text-gray-500">
                              {t('conversion.confidence')}: {Math.round(conv.confidence * 100)}%
                            </p>
                            {deltaE !== null && (
                              <p className="text-xs text-gray-400">
                                ΔE: {formatDeltaE(deltaE)}
                              </p>
                            )}
                          </div>
                          <a
                            href={conv.source_url}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="text-xs text-blue-600 hover:text-blue-800 flex-shrink-0"
                          >
                            {t('conversion.source')}
                          </a>
                        </div>
                      );
                    })}
                  </div>
                </div>
              ))}
            </div>
          )}

          {/* Similar Colors (Delta-E based) */}
          {(conversions.length === 0 || similarPaints.length > 0) && (
            <div>
              <h3 className="text-md font-semibold text-gray-900 mb-3">
                {t('conversion.similar')}
              </h3>
              {similarPaints.length === 0 ? (
                <p className="text-sm text-gray-500">{t('conversion.noData')}</p>
              ) : (
                <div className="space-y-2">
                  {similarPaints.map(({ paint: similarPaint, deltaE }) => (
                    <div
                      key={similarPaint.id}
                      className="flex items-center gap-3 p-2 bg-gray-50 rounded-lg"
                    >
                      <div
                        className="w-10 h-10 rounded border border-gray-200 flex-shrink-0"
                        style={{
                          backgroundColor: similarPaint.hex || '#e5e7eb',
                        }}
                      />
                      <div className="flex-1 min-w-0">
                        <p className="text-sm font-medium text-gray-900 truncate">
                          {i18n.language === 'ko' && similarPaint.name_ko
                            ? similarPaint.name_ko
                            : similarPaint.name_en}
                        </p>
                        <p className="text-xs text-gray-500">
                          {t(`brand.${similarPaint.brand}`)} · {similarPaint.line}
                        </p>
                      </div>
                      <div className="text-right flex-shrink-0">
                        <p
                          className={`text-sm font-medium ${
                            deltaE <= 2
                              ? 'text-green-600'
                              : deltaE <= 5
                              ? 'text-yellow-600'
                              : 'text-red-600'
                          }`}
                        >
                          ΔE: {formatDeltaE(deltaE)}
                        </p>
                        <p className="text-xs text-gray-400">
                          {getDeltaELabel(deltaE)}
                        </p>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}

          {conversions.length === 0 && similarPaints.length === 0 && (
            <p className="text-sm text-gray-500">{t('conversion.noData')}</p>
          )}
        </div>
      </div>
    </div>
  );
}
