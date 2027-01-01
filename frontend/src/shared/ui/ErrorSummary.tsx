import { useEffect, useRef } from 'react';
import type { MouseEvent } from 'react';

export interface ErrorSummaryItem {
  fieldId: string;
  message: string;
}

interface ErrorSummaryProps {
  title: string;
  errors: ErrorSummaryItem[];
}

/**
 * Receives focus whenever a submit fails, so screen readers read every problem at once;
 * each item links to its field.
 */
export function ErrorSummary({ title, errors }: ErrorSummaryProps) {
  const containerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (errors.length > 0) {
      containerRef.current?.focus();
    }
  }, [errors]);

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
