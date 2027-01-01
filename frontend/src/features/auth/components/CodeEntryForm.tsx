import { zodResolver } from '@hookform/resolvers/zod';
import { useForm } from 'react-hook-form';
import { useTranslation } from 'react-i18next';
import { useNavigate } from 'react-router';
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

import { useCodeLogin } from '../api/useLoginMutations';
import { isWellFormedAccessCode, normalizeAccessCode } from '../lib/normalize-access-code';

const codeEntrySchema = z.object({
  code: z
    .string()
    .trim()
    .min(1, 'auth.codeEntry.errors.required')
    .refine(isWellFormedAccessCode, 'auth.codeEntry.errors.format'),
});

type CodeEntryValues = z.infer<typeof codeEntrySchema>;

const FIELD_IDS = { code: 'access-code' } as const;

export function CodeEntryForm() {
  const { t } = useTranslation();
  const navigate = useNavigate();
  const codeLogin = useCodeLogin();
  const { register, handleSubmit, setError, formState } = useForm<CodeEntryValues>({
    resolver: zodResolver(codeEntrySchema),
    defaultValues: { code: '' },
  });

  const onSubmit = handleSubmit((values) => {
    if (codeLogin.isPending) return;
    codeLogin.mutate(
      { code: normalizeAccessCode(values.code) },
      {
        onSuccess: () => void navigate(paths.library, { replace: true }),
        onError: (error) => {
          if (isApiError(error) && error.status === 422) {
            applyServerFieldErrors(error, setError, ['code']);
          }
        },
      },
    );
  });

  const requestError = codeLogin.error;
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
        id={FIELD_IDS.code}
        label={t('auth.codeEntry.codeLabel')}
        hint={t('auth.codeEntry.codeHint')}
        error={fieldErrorText(formState.errors.code, t)}
        isRequired
      >
        {(controlProps) => (
          <Input
            {...controlProps}
            {...register('code')}
            type="text"
            inputMode="numeric"
            autoComplete="off"
            spellCheck={false}
            dir="ltr"
            maxLength={40}
            className="max-w-xs text-start text-2xl tracking-widest"
          />
        )}
      </Field>
      <Button
        type="submit"
        isLoading={codeLogin.isPending}
        loadingLabel={t('auth.codeEntry.submitting')}
      >
        {t('auth.codeEntry.submit')}
      </Button>
    </form>
  );
}
