import { createContext, useContext } from 'react';

/**
 * True once the user has navigated inside the app. Page headings then take focus so screen
 * readers announce the new page; on load, and after load-time redirects, focus stays put.
 */
export const RouteFocusContext = createContext(false);

export function useShouldFocusHeading(): boolean {
  return useContext(RouteFocusContext);
}
