import { useMutation, useQueryClient } from '@tanstack/react-query';

import { api } from '@/shared/lib/api-client';
import { isApiError } from '@/shared/lib/api-error';

import { anonymousSession, authKeys } from './useSession';

export function useLogout() {
  const queryClient = useQueryClient();

  function forgetSession() {
    queryClient.clear();
    queryClient.setQueryData(authKeys.session(), anonymousSession);
  }

  return useMutation({
    mutationFn: () => api.post<undefined>('/auth/logout/'),
    onSuccess: forgetSession,
    onError: (error) => {
      // An already-expired session is as good as logged out.
      if (isApiError(error) && error.status === 401) {
        forgetSession();
      }
    },
  });
}
