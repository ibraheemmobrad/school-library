import { useTranslation } from 'react-i18next';
import { Navigate } from 'react-router';

import { usePageTitle } from '@/shared/hooks/usePageTitle';
import { paths } from '@/shared/lib/paths';
import { PageHeading, TextLink } from '@/shared/ui';

import { useSession } from '../api/useSession';
import { CodeEntryForm } from '../components/CodeEntryForm';

export function CodeEntryPage() {
  const { t } = useTranslation();
  usePageTitle(t('auth.codeEntry.title'));
  const { data: session } = useSession();

  if (session?.kind === 'code_holder') {
    return <Navigate to={paths.library} replace />;
  }

  return (
    <div className="max-w-xl space-y-6">
      <PageHeading>{t('auth.codeEntry.title')}</PageHeading>
      <p className="text-lg text-slate-700">{t('auth.codeEntry.intro')}</p>
      <CodeEntryForm />
      <p>
        <TextLink to={paths.staffLogin}>{t('auth.codeEntry.staffLink')}</TextLink>
      </p>
    </div>
  );
}
