import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { Link, Outlet, useLocation } from 'react-router';

import { SessionControls } from '@/features/auth';
import { paths } from '@/shared/lib/paths';
import { RouteFocusContext } from '@/shared/lib/route-focus';
import { MAIN_CONTENT_ID, SkipLink } from '@/shared/ui';

export function AppLayout() {
  const { t } = useTranslation();
  const location = useLocation();
  const [initialLocationKey] = useState(location.key);
  const hasNavigated = location.key !== initialLocationKey;

  return (
    <RouteFocusContext value={hasNavigated}>
      <SkipLink label={t('app.skipToContent')} />
      <header className="border-b border-slate-300 bg-white">
        <div className="mx-auto flex max-w-4xl flex-wrap items-center justify-between gap-4 px-4 py-4">
          <Link
            to={paths.home}
            aria-label={t('app.homeLink')}
            className="text-xl font-bold text-slate-900 hover:underline"
          >
            {t('app.title')}
          </Link>
          <SessionControls />
        </div>
      </header>
      <main
        id={MAIN_CONTENT_ID}
        tabIndex={-1}
        className="mx-auto max-w-4xl px-4 py-10 focus:outline-none"
      >
        <Outlet />
      </main>
    </RouteFocusContext>
  );
}
