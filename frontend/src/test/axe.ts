import axe from 'axe-core';

/** Run axe against a rendered container and return human-readable violations. */
export async function findAccessibilityViolations(container: Element): Promise<string[]> {
  const results = await axe.run(container, {
    // jsdom cannot compute layout, so color contrast is verified in the browser instead.
    rules: { 'color-contrast': { enabled: false } },
  });
  return results.violations.map((violation) => `${violation.id}: ${violation.help}`);
}
