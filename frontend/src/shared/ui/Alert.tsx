import type { ReactNode } from 'react';

type AlertTone = 'error' | 'info';

const TONE_CLASSES: Record<AlertTone, string> = {
  error: 'border-red-700 bg-red-50 text-red-900',
  info: 'border-blue-700 bg-blue-50 text-blue-900',
};

interface AlertProps {
  tone: AlertTone;
  children: ReactNode;
}

/** Errors interrupt (role="alert"); information waits politely (role="status"). */
export function Alert({ tone, children }: AlertProps) {
  return (
    <div
      role={tone === 'error' ? 'alert' : 'status'}
      className={`rounded-md border-s-4 px-4 py-3 text-base ${TONE_CLASSES[tone]}`}
    >
      {children}
    </div>
  );
}
