import type { ReactNode } from 'react';

/** The page's single h1. It is focusable so the layout can move focus here after navigation. */
export function PageHeading({ children }: { children: ReactNode }) {
  return (
    <h1 tabIndex={-1} className="text-3xl font-bold text-slate-900 focus:outline-none">
      {children}
    </h1>
  );
}
