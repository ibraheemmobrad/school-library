import type { TFunction } from 'i18next';
import type { FieldError, FieldErrors, FieldValues, Path, UseFormSetError } from 'react-hook-form';

import type { ApiError } from './api-error';

const SERVER_ERROR_TYPE = 'server';

/**
 * Copies 422 field messages from the API onto the form. Returns true when at least one field
 * received an error, so the caller knows not to show a generic alert as well.
 */
export function applyServerFieldErrors<Values extends FieldValues>(
  error: ApiError,
  setError: UseFormSetError<Values>,
  fieldNames: readonly Path<Values>[],
): boolean {
  let applied = false;
  const fieldErrors = error.fieldErrors();
  for (const name of fieldNames) {
    const message = fieldErrors[name]?.[0];
    if (message !== undefined) {
      setError(name, { type: SERVER_ERROR_TYPE, message });
      applied = true;
    }
  }
  return applied;
}

/** Client errors carry translation keys; server errors already arrive as Arabic text. */
export function fieldErrorText(error: FieldError | undefined, t: TFunction): string | undefined {
  if (error?.message === undefined) {
    return undefined;
  }
  return error.type === SERVER_ERROR_TYPE ? error.message : t(error.message);
}

/** The translated message for a non-field API error code. */
export function apiErrorText(error: ApiError, t: TFunction): string {
  return t(`errors.${error.code}`, { defaultValue: t('errors.unexpected') });
}

/** Error-summary items, in form order, for the fields that currently have errors. */
export function errorSummaryItems<Values extends FieldValues>(
  errors: FieldErrors<Values>,
  fieldIds: Partial<Record<Path<Values>, string>>,
  t: TFunction,
): { fieldId: string; message: string }[] {
  const items: { fieldId: string; message: string }[] = [];
  for (const [name, fieldId] of Object.entries(fieldIds) as [Path<Values>, string][]) {
    const message = fieldErrorText(errors[name] as FieldError | undefined, t);
    if (message !== undefined) {
      items.push({ fieldId, message });
    }
  }
  return items;
}
