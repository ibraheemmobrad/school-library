import type { ReactNode } from 'react';
import { useTranslation } from 'react-i18next';

export interface FieldControlProps {
  id: string;
  'aria-describedby'?: string;
  'aria-invalid'?: true;
  'aria-required'?: true;
}

interface FieldProps {
  id: string;
  label: string;
  hint?: string;
  error?: string | undefined;
  isRequired?: boolean;
  children: (controlProps: FieldControlProps) => ReactNode;
}

/** Visible label, optional hint and error, all wired to the control for screen readers. */
export function Field({ id, label, hint, error, isRequired = false, children }: FieldProps) {
  const { t } = useTranslation();
  const hintId = hint === undefined ? undefined : `${id}-hint`;
  const errorId = error === undefined ? undefined : `${id}-error`;
  const describedBy = [errorId, hintId].filter(Boolean).join(' ');

  const controlProps: FieldControlProps = { id };
  if (describedBy !== '') controlProps['aria-describedby'] = describedBy;
  if (error !== undefined) controlProps['aria-invalid'] = true;
  if (isRequired) controlProps['aria-required'] = true;

  return (
    <div className="space-y-1">
      <label htmlFor={id} className="block text-base font-semibold text-slate-900">
        {label}
        {isRequired && (
          <span className="ms-1 font-normal text-slate-700">{t('form.required')}</span>
        )}
      </label>
      {hint !== undefined && (
        <p id={hintId} className="text-sm text-slate-700">
          {hint}
        </p>
      )}
      {error !== undefined && (
        <p id={errorId} className="text-sm font-semibold text-red-700">
          {error}
        </p>
      )}
      {children(controlProps)}
    </div>
  );
}
