import { useTranslation } from 'react-i18next';

import { useSession } from '@/features/auth';
import { usePageTitle } from '@/shared/hooks/usePageTitle';
import { formatDateTime } from '@/shared/lib/format';
import { PageHeading } from '@/shared/ui';

export function LibraryHomePage() {
  const { t } = useTranslation();
  usePageTitle(t('library.home.title'));
  const accessCode = useSession().data?.access_code ?? null;

  return (
    <div className="space-y-4">
      <PageHeading>{t('library.home.title')}</PageHeading>
      <p className="text-lg text-slate-700">{t('library.home.welcome')}</p>
      {accessCode !== null && (
        <>
          <p className="text-base text-slate-700">
            {t('library.home.codeLabel', { label: accessCode.label })}
          </p>
          {accessCode.expires_at !== null && (
            <p className="text-base text-slate-700">
              {t('library.home.expiresAt', { date: formatDateTime(accessCode.expires_at) })}
            </p>
          )}
        </>
      )}
    </div>
  );
}
