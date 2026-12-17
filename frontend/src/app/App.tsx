import { useTranslation } from 'react-i18next';

export function App() {
  const { t } = useTranslation();

  return (
    <main className="mx-auto max-w-3xl px-4 py-12">
      <h1 className="text-3xl font-bold text-slate-900">{t('app.title')}</h1>
      <p className="mt-4 text-lg text-slate-700">{t('app.tagline')}</p>
    </main>
  );
}
