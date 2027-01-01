import { useMutation, useQueryClient } from '@tanstack/react-query';

import { api } from '@/shared/lib/api-client';

import type { CodeLoginInput, Session, StaffLoginInput } from '../types';
import { authKeys, sessionQueryOptions } from './useSession';

function useSessionMutation<Input>(path: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (input: Input) => {
      // Make sure the CSRF cookie exists before the first unsafe request.
      await queryClient.query({ ...sessionQueryOptions, staleTime: 'static' });
      return api.post<Session>(path, input);
    },
    onSuccess: (session) => {
      // Data cached for a previous session must never leak into the new one.
      queryClient.removeQueries({ predicate: (query) => query.queryKey[0] !== authKeys.all[0] });
      queryClient.setQueryData(authKeys.session(), session);
    },
  });
}

export function useStaffLogin() {
  return useSessionMutation<StaffLoginInput>('/auth/login/');
}

export function useCodeLogin() {
  return useSessionMutation<CodeLoginInput>('/auth/code-login/');
}
