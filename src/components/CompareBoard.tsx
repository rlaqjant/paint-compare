import { useTranslation } from 'react-i18next';
import type { Paint } from '../types';
import { getContrastColor, calculateDeltaE, formatDeltaE } from '../utils/colorUtils';

interface CompareBoardProps {
  paints: Paint[];
  onRemove: (paintId: string) => void;
  onClear: () => void;
}

export function CompareBoard({ paints, onRemove, onClear }: CompareBoardProps) {
  const { t, i18n } = useTranslation();

  if (paints.length === 0) {
    return (
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <h2 className="text-lg font-semibold text-gray-900 mb-2">
          {t('compare.title')}
        </h2>
        <p className="text-gray-500 text-sm">{t('compare.empty')}</p>
      </div>
    );
  }

  return (
    <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-4">
      <div className="flex items-center justify-between mb-4">
        <div>
          <h2 className="text-lg font-semibold text-gray-900">
            {t('compare.title')}
          </h2>
          <p className="text-sm text-gray-500">
            {t('compare.count', { count: paints.length })}
          </p>
        </div>
        <button
          onClick={onClear}
          className="px-3 py-1.5 rounded-lg text-sm font-medium text-red-600 hover:bg-red-50 transition-colors"
        >
          {t('compare.clear')}
        </button>
      </div>

      {/* Color Swatches Row */}
      <div className="flex gap-2 mb-4 overflow-x-auto pb-2">
        {paints.map((paint) => {
          const displayName =
            i18n.language === 'ko' && paint.name_ko ? paint.name_ko : paint.name_en;
          return (
            <div
              key={paint.id}
              className="flex-shrink-0 w-24 rounded-lg overflow-hidden border border-gray-200"
            >
              <div
                className="h-16 flex items-center justify-center text-xs"
                style={{
                  backgroundColor: paint.hex || '#e5e7eb',
                  color: paint.hex ? getContrastColor(paint.hex) : '#000',
                }}
              >
                {paint.hex || 'N/A'}
              </div>
              <div className="p-2 bg-white">
                <p className="text-xs font-medium text-gray-900 truncate">
                  {displayName}
                </p>
                <p className="text-xs text-gray-500 truncate">
                  {t(`brand.${paint.brand}`)}
                </p>
                <button
                  onClick={() => onRemove(paint.id)}
                  className="mt-1 text-xs text-red-600 hover:text-red-700"
                >
                  ✕ Remove
                </button>
              </div>
            </div>
          );
        })}
      </div>

      {/* Delta-E Comparison Matrix */}
      {paints.length >= 2 && (
        <div className="mt-4">
          <h3 className="text-sm font-medium text-gray-700 mb-2">
            {t('conversion.deltaE')}
          </h3>
          <div className="overflow-x-auto">
            <table className="min-w-full text-xs">
              <thead>
                <tr>
                  <th className="p-2 text-left"></th>
                  {paints.map((paint) => (
                    <th key={paint.id} className="p-2 text-center">
                      <span className="truncate max-w-[60px] block">
                        {i18n.language === 'ko' && paint.name_ko ? paint.name_ko : paint.name_en}
                      </span>
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {paints.map((paint1, i) => (
                  <tr key={paint1.id}>
                    <td className="p-2 font-medium">
                      {i18n.language === 'ko' && paint1.name_ko ? paint1.name_ko : paint1.name_en}
                    </td>
                    {paints.map((paint2, j) => {
                      if (i === j) {
                        return (
                          <td
                            key={paint2.id}
                            className="p-2 text-center bg-gray-100"
                          >
                            -
                          </td>
                        );
                      }
                      const deltaE =
                        paint1.hex && paint2.hex
                          ? calculateDeltaE(paint1.hex, paint2.hex)
                          : null;
                      const bgColor =
                        deltaE !== null
                          ? deltaE <= 2
                            ? 'bg-green-100'
                            : deltaE <= 5
                            ? 'bg-yellow-100'
                            : 'bg-red-100'
                          : 'bg-gray-50';
                      return (
                        <td
                          key={paint2.id}
                          className={`p-2 text-center ${bgColor}`}
                        >
                          {formatDeltaE(deltaE)}
                        </td>
                      );
                    })}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
