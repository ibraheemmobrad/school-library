import i18n from 'i18next';
import { initReactI18next } from 'react-i18next';

import ar from '@/locales/ar.json';

export const defaultLanguage = 'ar';

void i18n.use(initReactI18next).init({
  resources: { ar: { translation: ar } },
  lng: defaultLanguage,
  fallbackLng: defaultLanguage,
  interpolation: { escapeValue: false },
  returnNull: false,
});

export default i18n;
