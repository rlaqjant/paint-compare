import { useTranslation } from 'react-i18next';

const BRAND_LINKS = [
  { name: 'Citadel (Games Workshop)', url: 'https://www.games-workshop.com/' },
  { name: 'Vallejo', url: 'https://acrylicosvallejo.com/' },
  { name: 'The Army Painter', url: 'https://thearmypainter.com/' },
  { name: 'AK Interactive', url: 'https://ak-interactive.com/' },
];

const DATA_SOURCES = [
  {
    name: 'Paint Conversion Chart',
    url: 'https://redgrimm.github.io/paint-conversion/',
  },
];

export function DisclaimerPage() {
  const { t } = useTranslation();

  return (
    <div className="max-w-3xl mx-auto">
      <h1 className="text-2xl font-bold text-gray-900 mb-6">
        {t('disclaimer.title')}
      </h1>

      <div className="space-y-6">
        {/* Color Note */}
        <section className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-3">
            {t('disclaimer.colorNote')}
          </h2>
          <p className="text-gray-600 text-sm leading-relaxed">
            {t('disclaimer.colorNoteText')}
          </p>
        </section>

        {/* Trademark Notice */}
        <section className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-3">
            {t('disclaimer.trademark')}
          </h2>
          <p className="text-gray-600 text-sm leading-relaxed">
            {t('disclaimer.trademarkText')}
          </p>
        </section>

        {/* Data Sources */}
        <section className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-3">
            {t('disclaimer.dataSources')}
          </h2>
          <p className="text-gray-600 text-sm leading-relaxed mb-4">
            {t('disclaimer.dataSourcesText')}
          </p>
          <ul className="space-y-2">
            {DATA_SOURCES.map((source) => (
              <li key={source.url}>
                <a
                  href={source.url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-blue-600 hover:text-blue-800 text-sm"
                >
                  {source.name} ↗
                </a>
              </li>
            ))}
          </ul>
        </section>

        {/* Related Links */}
        <section className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-3">
            {t('disclaimer.links')}
          </h2>
          <ul className="space-y-2">
            {BRAND_LINKS.map((link) => (
              <li key={link.url}>
                <a
                  href={link.url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-blue-600 hover:text-blue-800 text-sm"
                >
                  {link.name} ↗
                </a>
              </li>
            ))}
          </ul>
        </section>
      </div>
    </div>
  );
}
