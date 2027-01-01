import { useTranslation } from 'react-i18next';
import { Navigate } from 'react-router';

import { paths } from '@/shared/lib/paths';
import { ErrorState, LoadingState } from '@/shared/ui';

import { useSession } from '../api/useSession';
import type { SessionKind } from '../types';

const HOME_BY_KIND: Record<SessionKind, string> = {
  anonymous: paths.codeEntry,
  code_holder: paths.library,
  staff: paths.staffHome,
};

/** Sends each visitor to their own start page. */
export function SessionRedirect() {
  const { t } = useTranslation();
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
  return <Navigate to={HOME_BY_KIND[session.data.kind]} replace />;
}
