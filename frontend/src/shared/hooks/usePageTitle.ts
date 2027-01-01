import { useEffect } from 'react';
import { useTranslation } from 'react-i18next';

/** Sets the browser tab title, which screen readers announce when the page changes. */
export function usePageTitle(pageTitle: string): void {
  const { t } = useTranslation();
  const appTitle = t('app.title');

  useEffect(() => {
    document.title = pageTitle === appTitle ? appTitle : `${pageTitle} – ${appTitle}`;
  }, [pageTitle, appTitle]);
}
