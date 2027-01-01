import { queryOptions, useQuery } from '@tanstack/react-query';

import { api } from '@/shared/lib/api-client';

import type { Session } from '../types';

export const authKeys = {
  all: ['auth'] as const,
  session: () => [...authKeys.all, 'session'] as const,
};

export const anonymousSession: Session = { kind: 'anonymous', user: null, access_code: null };

export const sessionQueryOptions = queryOptions({
  queryKey: authKeys.session(),
  // Also sets the CSRF cookie that every later unsafe request needs.
  queryFn: ({ signal }) => api.get<Session>('/auth/session/', { signal }),
  staleTime: 60_000,
});

export function useSession() {
  return useQuery(sessionQueryOptions);
}
