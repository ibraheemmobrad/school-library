import { useEffect, useRef } from 'react';
import type { ReactNode } from 'react';

import { useShouldFocusHeading } from '@/shared/lib/route-focus';

/** The page's single h1. After an in-app navigation it takes focus to announce the new page. */
export function PageHeading({ children }: { children: ReactNode }) {
  const headingRef = useRef<HTMLHeadingElement>(null);
  const shouldFocus = useShouldFocusHeading();

  useEffect(() => {
    if (shouldFocus) {
      headingRef.current?.focus();
    }
  }, [shouldFocus]);

  return (
    <h1
      ref={headingRef}
      tabIndex={-1}
      className="text-3xl font-bold text-slate-900 focus:outline-none"
    >
      {children}
    </h1>
  );
}
