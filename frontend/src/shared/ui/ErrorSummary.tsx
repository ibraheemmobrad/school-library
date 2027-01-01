import { useEffect, useRef } from 'react';
import type { MouseEvent } from 'react';

export interface ErrorSummaryItem {
  fieldId: string;
  message: string;
}

interface ErrorSummaryProps {
  title: string;
  errors: ErrorSummaryItem[];
  /** Changes on every failed submit (e.g. React Hook Form's `submitCount`). */
  focusKey: number;
}

/**
 * Receives focus after each failed submit (never while the user types), so screen readers read
 * every problem at once; each item links to its field.
 */
export function ErrorSummary({ title, errors, focusKey }: ErrorSummaryProps) {
  const containerRef = useRef<HTMLDivElement>(null);
  const hasErrors = errors.length > 0;

  useEffect(() => {
    if (focusKey > 0 && hasErrors) {
      containerRef.current?.focus();
    }
    // Focus must follow submits only, not every change of the error list.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [focusKey]);

  if (errors.length === 0) {
    return null;
  }

  function focusField(event: MouseEvent<HTMLAnchorElement>, fieldId: string) {
    event.preventDefault();
    document.getElementById(fieldId)?.focus();
  }

  return (
    <div
      ref={containerRef}
      tabIndex={-1}
      aria-labelledby="error-summary-title"
      className="rounded-md border-2 border-red-700 bg-red-50 p-4"
    >
      <h2 id="error-summary-title" className="text-lg font-bold text-red-900">
        {title}
      </h2>
      <ul className="mt-2 list-disc space-y-1 ps-6">
        {errors.map((error) => (
          <li key={error.fieldId}>
            <a
              href={`#${error.fieldId}`}
              onClick={(event) => {
                focusField(event, error.fieldId);
              }}
              className="text-red-900 underline"
            >
              {error.message}
            </a>
          </li>
        ))}
      </ul>
    </div>
  );
}
