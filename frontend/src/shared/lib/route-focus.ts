import { createContext, useContext } from 'react';

/**
 * True once the user has navigated inside the app. Page headings then take focus so screen
 * readers announce the new page; on the first page load focus stays where the browser put it.
 */
export const RouteFocusContext = createContext(false);

export function useShouldFocusHeading(): boolean {
  return useContext(RouteFocusContext);
}
