import type { ReactNode } from 'react';
import { useTranslation } from 'react-i18next';
import { Navigate, useLocation } from 'react-router';

import { paths } from '@/shared/lib/paths';
import { ErrorState, LoadingState } from '@/shared/ui';

import { useSession } from '../api/useSession';
import type { SessionKind } from '../types';

interface RequireSessionProps {
  allow: readonly SessionKind[];
  children: ReactNode;
}

/** UI guard only; the API enforces every permission on its own. */
export function RequireSession({ allow, children }: RequireSessionProps) {
  const { t } = useTranslation();
  const location = useLocation();
  const session = useSession();

  if (session.isPending) {
    return <LoadingState label={t('app.loading')} />;
  }
  if (session.isError) {
    return (
      <ErrorState
        message={t('errors.network_error')}
        retryLabel={t('routes.error.reload')}
        onRetry={() => void session.refetch()}
      />
    );
  }
  if (allow.includes(session.data.kind)) {
    return children;
  }
  const loginPath = allow.includes('code_holder') ? paths.codeEntry : paths.staffLogin;
  return <Navigate to={loginPath} replace state={{ from: location.pathname }} />;
}
