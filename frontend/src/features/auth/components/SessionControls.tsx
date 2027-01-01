import { useTranslation } from 'react-i18next';
import { useNavigate } from 'react-router';

import { paths } from '@/shared/lib/paths';
import { Button } from '@/shared/ui';

import { useLogout } from '../api/useLogout';
import { useSession } from '../api/useSession';

/** Who is signed in, and the way out. Renders nothing for anonymous visitors. */
export function SessionControls() {
  const { t } = useTranslation();
  const navigate = useNavigate();
  const { data: session } = useSession();
  const logout = useLogout();

  if (session === undefined || session.kind === 'anonymous') {
    return null;
  }

  const who =
    session.kind === 'staff' && session.user !== null
      ? t('auth.signedInAsStaff', { name: session.user.full_name })
      : t('auth.signedInWithCode', { label: session.access_code?.label ?? '' });

  function handleLogout() {
    logout.mutate(undefined, {
      onSettled: () => void navigate(paths.home, { replace: true }),
    });
  }

  return (
    <div className="flex flex-wrap items-center gap-4">
      <p className="text-base text-slate-700">{who}</p>
      <Button
        variant="secondary"
        onClick={handleLogout}
        isLoading={logout.isPending}
        loadingLabel={t('auth.loggingOut')}
      >
        {t('auth.logout')}
      </Button>
    </div>
  );
}
