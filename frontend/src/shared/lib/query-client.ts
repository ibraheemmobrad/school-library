import { QueryClient } from '@tanstack/react-query';

import { isApiError } from './api-error';

const MAX_NETWORK_RETRIES = 2;

function shouldRetry(failureCount: number, error: unknown): boolean {
  // Client errors (4xx) will not succeed on retry; network errors and 5xx may.
  if (isApiError(error) && error.status >= 400 && error.status < 500) {
    return false;
  }
  return failureCount < MAX_NETWORK_RETRIES;
}

export function createQueryClient(): QueryClient {
  return new QueryClient({
    defaultOptions: {
      queries: {
        retry: shouldRetry,
        staleTime: 30_000,
        // Content must not change under a screen-reader user just because the tab regained focus.
        refetchOnWindowFocus: false,
      },
      mutations: { retry: false },
    },
  });
}
