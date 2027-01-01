import { useTranslation } from 'react-i18next';

import { usePageTitle } from '@/shared/hooks/usePageTitle';
import { paths } from '@/shared/lib/paths';
import { PageHeading, TextLink } from '@/shared/ui';

export function NotFoundPage() {
  const { t } = useTranslation();
  usePageTitle(t('routes.notFound.title'));

  return (
    <div className="space-y-6">
      <PageHeading>{t('routes.notFound.title')}</PageHeading>
      <p className="text-lg text-slate-700">{t('routes.notFound.body')}</p>
      <p>
        <TextLink to={paths.home}>{t('routes.notFound.homeLink')}</TextLink>
      </p>
    </div>
  );
}
