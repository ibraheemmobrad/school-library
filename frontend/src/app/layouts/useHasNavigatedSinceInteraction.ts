import { useEffect, useRef, useState } from 'react';
import { useLocation } from 'react-router';

/**
 * True once the location changes after the user's first key press or pointer press. Redirects
 * that happen on load (e.g. `/` to `/enter`) therefore leave focus at the top of the document,
 * so the skip link stays the first Tab stop.
 */
export function useHasNavigatedSinceInteraction(): boolean {
  const location = useLocation();
  const currentKey = useRef(location.key);
  const [keyAtFirstInteraction, setKeyAtFirstInteraction] = useState<string | null>(null);

  useEffect(() => {
    currentKey.current = location.key;
  }, [location.key]);

  useEffect(() => {
    if (keyAtFirstInteraction !== null) return undefined;
    const recordInteraction = () => {
      setKeyAtFirstInteraction(currentKey.current);
    };
    const options = { capture: true, once: true } as const;
    window.addEventListener('keydown', recordInteraction, options);
    window.addEventListener('pointerdown', recordInteraction, options);
    return () => {
      window.removeEventListener('keydown', recordInteraction, options);
      window.removeEventListener('pointerdown', recordInteraction, options);
    };
  }, [keyAtFirstInteraction]);

  return keyAtFirstInteraction !== null && location.key !== keyAtFirstInteraction;
}
