import { useTranslation } from 'react-i18next';
import { isRouteErrorResponse, useRouteError } from 'react-router';

import { usePageTitle } from '@/shared/hooks/usePageTitle';
import { Button, PageHeading } from '@/shared/ui';

import { NotFoundPage } from './NotFoundPage';

export function RouteErrorBoundary() {
  const { t } = useTranslation();
  const error = useRouteError();
  usePageTitle(t('routes.error.title'));

  if (isRouteErrorResponse(error) && error.status === 404) {
    return <NotFoundPage />;
  }

  return (
    <div role="alert" className="space-y-6">
      <PageHeading>{t('routes.error.title')}</PageHeading>
      <p className="text-lg text-slate-700">{t('routes.error.body')}</p>
      <Button
        onClick={() => {
          window.location.reload();
        }}
      >
        {t('routes.error.reload')}
      </Button>
    </div>
  );
}
