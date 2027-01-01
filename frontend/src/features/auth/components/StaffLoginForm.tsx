import { zodResolver } from '@hookform/resolvers/zod';
import { useForm } from 'react-hook-form';
import { useTranslation } from 'react-i18next';
import { useLocation, useNavigate } from 'react-router';
import { z } from 'zod';

import { isApiError } from '@/shared/lib/api-error';
import {
  apiErrorText,
  applyServerFieldErrors,
  errorSummaryItems,
  fieldErrorText,
} from '@/shared/lib/form-errors';
import { paths } from '@/shared/lib/paths';
import { Alert, Button, ErrorSummary, Field, Input } from '@/shared/ui';

import { useStaffLogin } from '../api/useLoginMutations';

const staffLoginSchema = z.object({
  email: z
    .string()
    .trim()
    .min(1, 'auth.staffLogin.errors.emailRequired')
    .pipe(z.email('auth.staffLogin.errors.emailInvalid')),
  password: z.string().min(1, 'auth.staffLogin.errors.passwordRequired'),
});

type StaffLoginValues = z.infer<typeof staffLoginSchema>;

const FIELD_IDS = { email: 'staff-email', password: 'staff-password' } as const;

function redirectTarget(state: unknown): string {
  if (typeof state === 'object' && state !== null && 'from' in state) {
    const { from } = state;
    if (typeof from === 'string' && from.startsWith(paths.staffHome)) return from;
  }
  return paths.staffHome;
}

export function StaffLoginForm() {
  const { t } = useTranslation();
  const navigate = useNavigate();
  const location = useLocation();
  const staffLogin = useStaffLogin();
  const { register, handleSubmit, setError, formState } = useForm<StaffLoginValues>({
    resolver: zodResolver(staffLoginSchema),
    defaultValues: { email: '', password: '' },
  });

  const onSubmit = handleSubmit((values) => {
    if (staffLogin.isPending) return;
    staffLogin.mutate(values, {
      onSuccess: () => void navigate(redirectTarget(location.state), { replace: true }),
      onError: (error) => {
        if (isApiError(error) && error.status === 422) {
          applyServerFieldErrors(error, setError, ['email', 'password']);
        }
      },
    });
  });

  const requestError = staffLogin.error;
  const showRequestError =
    requestError !== null && !(isApiError(requestError) && requestError.status === 422);

  return (
    <form noValidate onSubmit={(event) => void onSubmit(event)} className="space-y-6">
      <ErrorSummary
        title={t('form.errorSummaryTitle')}
        errors={errorSummaryItems(formState.errors, FIELD_IDS, t)}
        focusKey={formState.submitCount}
      />
      {showRequestError && (
        <Alert tone="error">
          {isApiError(requestError) ? apiErrorText(requestError, t) : t('errors.unexpected')}
        </Alert>
      )}
      <Field
        id={FIELD_IDS.email}
        label={t('auth.staffLogin.emailLabel')}
        error={fieldErrorText(formState.errors.email, t)}
        isRequired
      >
        {(controlProps) => (
          <Input
            {...controlProps}
            {...register('email')}
            type="email"
            autoComplete="username"
            dir="ltr"
          />
        )}
      </Field>
      <Field
        id={FIELD_IDS.password}
        label={t('auth.staffLogin.passwordLabel')}
        error={fieldErrorText(formState.errors.password, t)}
        isRequired
      >
        {(controlProps) => (
          <Input
            {...controlProps}
            {...register('password')}
            type="password"
            autoComplete="current-password"
            dir="ltr"
          />
        )}
      </Field>
      <Button
        type="submit"
        isLoading={staffLogin.isPending}
        loadingLabel={t('auth.staffLogin.submitting')}
      >
        {t('auth.staffLogin.submit')}
      </Button>
    </form>
  );
}
