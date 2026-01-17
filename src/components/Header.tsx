import { useTranslation } from 'react-i18next';

interface HeaderProps {
  currentPage: 'home' | 'disclaimer';
  onNavigate: (page: 'home' | 'disclaimer') => void;
}

export function Header({ currentPage, onNavigate }: HeaderProps) {
  const { t, i18n } = useTranslation();

  const toggleLanguage = () => {
    const newLang = i18n.language === 'ko' ? 'en' : 'ko';
    i18n.changeLanguage(newLang);
    localStorage.setItem('language', newLang);
  };

  return (
    <header className="bg-white shadow-sm border-b border-gray-200">
      <div className="max-w-7xl mx-auto px-4 py-4">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">
              {t('app.title')}
            </h1>
            <p className="text-sm text-gray-500">{t('app.subtitle')}</p>
          </div>

          <div className="flex items-center gap-4">
            <nav className="flex gap-2">
              <button
                onClick={() => onNavigate('home')}
                className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
                  currentPage === 'home'
                    ? 'bg-blue-100 text-blue-700'
                    : 'text-gray-600 hover:bg-gray-100'
                }`}
              >
                {t('nav.home')}
              </button>
              <button
                onClick={() => onNavigate('disclaimer')}
                className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
                  currentPage === 'disclaimer'
                    ? 'bg-blue-100 text-blue-700'
                    : 'text-gray-600 hover:bg-gray-100'
                }`}
              >
                {t('nav.disclaimer')}
              </button>
            </nav>

            <button
              onClick={toggleLanguage}
              className="px-3 py-1.5 rounded-lg border border-gray-300 text-sm font-medium hover:bg-gray-50 transition-colors"
            >
              {i18n.language === 'ko' ? 'EN' : '한국어'}
            </button>
          </div>
        </div>
      </div>
    </header>
  );
}
