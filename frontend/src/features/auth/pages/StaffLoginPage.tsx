import { useTranslation } from 'react-i18next';
import { Navigate } from 'react-router';

import { usePageTitle } from '@/shared/hooks/usePageTitle';
import { paths } from '@/shared/lib/paths';
import { PageHeading, TextLink } from '@/shared/ui';

import { useSession } from '../api/useSession';
import { StaffLoginForm } from '../components/StaffLoginForm';

export function StaffLoginPage() {
  const { t } = useTranslation();
  usePageTitle(t('auth.staffLogin.title'));
  const { data: session } = useSession();

  if (session?.kind === 'staff') {
    return <Navigate to={paths.staffHome} replace />;
  }

  return (
    <div className="max-w-xl space-y-6">
      <PageHeading>{t('auth.staffLogin.title')}</PageHeading>
      <StaffLoginForm />
      <p className="text-base text-slate-700">{t('auth.staffLogin.forgotPassword')}</p>
      <p>
        <TextLink to={paths.codeEntry}>{t('auth.staffLogin.codeLink')}</TextLink>
      </p>
    </div>
  );
}
