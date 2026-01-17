import { useState, useEffect, useMemo, useCallback } from 'react';
import { useTranslation } from 'react-i18next';
import {
  Header,
  FilterBar,
  PaintGrid,
  CompareBoard,
  ConversionModal,
} from './components';
import { DisclaimerPage } from './pages/DisclaimerPage';
import type { Paint, Conversion, Brand, PaintType } from './types';
import {
  loadPaints,
  loadConversions,
  getConversionsForPaint,
  getUniqueBrands,
  getUniqueTypes,
} from './utils/dataLoader';
import { calculateDeltaE } from './utils/colorUtils';

const MAX_COMPARE = 8;
const SIMILAR_COUNT = 5;

function App() {
  const { t } = useTranslation();

  // Data state
  const [paints, setPaints] = useState<Paint[]>([]);
  const [conversions, setConversions] = useState<Conversion[]>([]);
  const [loading, setLoading] = useState(true);

  // UI state
  const [currentPage, setCurrentPage] = useState<'home' | 'disclaimer'>('home');
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedBrand, setSelectedBrand] = useState<Brand | 'all'>('all');
  const [selectedType, setSelectedType] = useState<PaintType | 'all'>('all');
  const [compareIds, setCompareIds] = useState<Set<string>>(new Set());
  const [conversionPaint, setConversionPaint] = useState<Paint | null>(null);

  // Load data
  useEffect(() => {
    async function load() {
      try {
        const [paintsData, conversionsData] = await Promise.all([
          loadPaints(),
          loadConversions(),
        ]);
        setPaints(paintsData);
        setConversions(conversionsData);
      } catch (error) {
        console.error('Failed to load data:', error);
      } finally {
        setLoading(false);
      }
    }
    load();
  }, []);

  // Get unique filter options
  const brands = useMemo(() => getUniqueBrands(paints), [paints]);
  const types = useMemo(() => getUniqueTypes(paints), [paints]);

  // Filter paints
  const filteredPaints = useMemo(() => {
    return paints.filter((paint) => {
      // Search filter
      if (searchQuery) {
        const query = searchQuery.toLowerCase();
        const matchesName =
          paint.name_ko.toLowerCase().includes(query) ||
          paint.name_en.toLowerCase().includes(query);
        const matchesBrand = paint.brand.toLowerCase().includes(query);
        const matchesLine = paint.line.toLowerCase().includes(query);
        if (!matchesName && !matchesBrand && !matchesLine) return false;
      }

      // Brand filter
      if (selectedBrand !== 'all' && paint.brand !== selectedBrand) {
        return false;
      }

      // Type filter
      if (selectedType !== 'all' && paint.type !== selectedType) {
        return false;
      }

      return true;
    });
  }, [paints, searchQuery, selectedBrand, selectedType]);

  // Get compared paints
  const comparePaints = useMemo(() => {
    return paints.filter((p) => compareIds.has(p.id));
  }, [paints, compareIds]);

  // Toggle compare
  const handleToggleCompare = useCallback((paint: Paint) => {
    setCompareIds((prev) => {
      const next = new Set(prev);
      if (next.has(paint.id)) {
        next.delete(paint.id);
      } else if (next.size < MAX_COMPARE) {
        next.add(paint.id);
      }
      return next;
    });
  }, []);

  // Clear compare
  const handleClearCompare = useCallback(() => {
    setCompareIds(new Set());
  }, []);

  // Remove from compare
  const handleRemoveFromCompare = useCallback((paintId: string) => {
    setCompareIds((prev) => {
      const next = new Set(prev);
      next.delete(paintId);
      return next;
    });
  }, []);

  // Show conversions modal
  const handleShowConversions = useCallback((paint: Paint) => {
    setConversionPaint(paint);
  }, []);

  // Close conversions modal
  const handleCloseConversions = useCallback(() => {
    setConversionPaint(null);
  }, []);

  // Get similar paints for conversion modal
  const similarPaints = useMemo(() => {
    if (!conversionPaint || !conversionPaint.hex) return [];

    const otherBrandPaints = paints.filter(
      (p) => p.brand !== conversionPaint.brand && p.hex
    );

    const withDeltaE = otherBrandPaints
      .map((p) => ({
        paint: p,
        deltaE: calculateDeltaE(conversionPaint.hex!, p.hex!) ?? Infinity,
      }))
      .filter((item) => item.deltaE !== Infinity)
      .sort((a, b) => a.deltaE - b.deltaE)
      .slice(0, SIMILAR_COUNT);

    return withDeltaE;
  }, [conversionPaint, paints]);

  // Get conversions for selected paint
  const paintConversions = useMemo(() => {
    if (!conversionPaint) return [];
    return getConversionsForPaint(conversions, conversionPaint.id);
  }, [conversionPaint, conversions]);

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-gray-500">Loading...</div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <Header currentPage={currentPage} onNavigate={setCurrentPage} />

      <main className="max-w-7xl mx-auto px-4 py-6">
        {currentPage === 'home' ? (
          <div className="space-y-6">
            {/* Filter Bar */}
            <FilterBar
              searchQuery={searchQuery}
              onSearchChange={setSearchQuery}
              selectedBrand={selectedBrand}
              onBrandChange={setSelectedBrand}
              selectedType={selectedType}
              onTypeChange={setSelectedType}
              brands={brands}
              types={types}
            />

            {/* Compare Board */}
            <CompareBoard
              paints={comparePaints}
              onRemove={handleRemoveFromCompare}
              onClear={handleClearCompare}
            />

            {/* Results count */}
            <div className="text-sm text-gray-500">
              {filteredPaints.length} colors found
            </div>

            {/* Paint Grid */}
            <PaintGrid
              paints={filteredPaints}
              compareIds={compareIds}
              onToggleCompare={handleToggleCompare}
              onShowConversions={handleShowConversions}
              maxCompare={MAX_COMPARE}
            />
          </div>
        ) : (
          <DisclaimerPage />
        )}
      </main>

      {/* Footer */}
      <footer className="mt-12 py-6 border-t border-gray-200">
        <div className="text-center text-sm text-gray-500">
          {t('footer.madeWith')}
        </div>
      </footer>

      {/* Conversion Modal */}
      {conversionPaint && (
        <ConversionModal
          paint={conversionPaint}
          conversions={paintConversions}
          allPaints={paints}
          similarPaints={similarPaints}
          onClose={handleCloseConversions}
        />
      )}
    </div>
  );
}

export default App;
