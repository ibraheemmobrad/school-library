import { Outlet } from 'react-router';
import type { RouteObject } from 'react-router';

import { RequireSession, SessionRedirect } from '@/features/auth';
import { paths } from '@/shared/lib/paths';

import { AppLayout } from './layouts/AppLayout';
import { NotFoundPage } from './routes/NotFoundPage';
import { RouteErrorBoundary } from './routes/RouteErrorBoundary';

const errorElement = <RouteErrorBoundary />;

export const routes: RouteObject[] = [
  {
    element: <AppLayout />,
    errorElement,
    children: [
      { path: paths.home, element: <SessionRedirect />, errorElement },
      {
        path: paths.codeEntry,
        errorElement,
        lazy: async () => ({ Component: (await import('@/features/auth')).CodeEntryPage }),
      },
      {
        path: paths.staffLogin,
        errorElement,
        lazy: async () => ({ Component: (await import('@/features/auth')).StaffLoginPage }),
      },
      {
        path: paths.library,
        element: (
          <RequireSession allow={['code_holder']}>
            <Outlet />
          </RequireSession>
        ),
        errorElement,
        children: [
          {
            index: true,
            errorElement,
            lazy: async () => ({
              Component: (await import('@/features/library')).LibraryHomePage,
            }),
          },
        ],
      },
      {
        path: paths.staffHome,
        element: (
          <RequireSession allow={['staff']}>
            <Outlet />
          </RequireSession>
        ),
        errorElement,
        children: [
          {
            index: true,
            errorElement,
            lazy: async () => ({ Component: (await import('@/features/staff')).StaffHomePage }),
          },
        ],
      },
      { path: '*', element: <NotFoundPage /> },
    ],
  },
];
