import { useTranslation } from 'react-i18next';
import type { Brand, PaintType } from '../types';

interface FilterBarProps {
  searchQuery: string;
  onSearchChange: (query: string) => void;
  selectedBrand: Brand | 'all';
  onBrandChange: (brand: Brand | 'all') => void;
  selectedType: PaintType | 'all';
  onTypeChange: (type: PaintType | 'all') => void;
  brands: string[];
  types: string[];
}

export function FilterBar({
  searchQuery,
  onSearchChange,
  selectedBrand,
  onBrandChange,
  selectedType,
  onTypeChange,
  brands,
  types,
}: FilterBarProps) {
  const { t } = useTranslation();

  return (
    <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-4 mb-6">
      <div className="flex flex-wrap gap-4">
        <div className="flex-1 min-w-[200px]">
          <label className="block text-sm font-medium text-gray-700 mb-1">
            {t('filter.search')}
          </label>
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => onSearchChange(e.target.value)}
            placeholder={t('filter.search')}
            className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none"
          />
        </div>

        <div className="w-48">
          <label className="block text-sm font-medium text-gray-700 mb-1">
            {t('filter.brand')}
          </label>
          <select
            value={selectedBrand}
            onChange={(e) => onBrandChange(e.target.value as Brand | 'all')}
            className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none bg-white"
          >
            <option value="all">{t('filter.all')}</option>
            {brands.map((brand) => (
              <option key={brand} value={brand}>
                {t(`brand.${brand}`)}
              </option>
            ))}
          </select>
        </div>

        <div className="w-48">
          <label className="block text-sm font-medium text-gray-700 mb-1">
            {t('filter.type')}
          </label>
          <select
            value={selectedType}
            onChange={(e) => onTypeChange(e.target.value as PaintType | 'all')}
            className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none bg-white"
          >
            <option value="all">{t('filter.all')}</option>
            {types.map((type) => (
              <option key={type} value={type}>
                {t(`type.${type}`)}
              </option>
            ))}
          </select>
        </div>
      </div>
    </div>
  );
}
