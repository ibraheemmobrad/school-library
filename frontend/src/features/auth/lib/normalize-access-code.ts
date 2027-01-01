// Mirrors backend apps/access_codes/formatting.py: Arabic-Indic (U+0660..) and Extended
// Arabic-Indic (U+06F0..) digits become ASCII; spaces, dashes and direction marks are dropped.
const ARABIC_INDIC_ZERO = 0x0660;
const EXTENDED_ARABIC_INDIC_ZERO = 0x06f0;
const SEPARATORS = /[\s\-\u200e\u200f]/g;

export const ACCESS_CODE_LENGTH = 10;

export function normalizeAccessCode(raw: string): string {
  return raw
    .replace(/[\u0660-\u0669]/g, (digit) => String(digit.charCodeAt(0) - ARABIC_INDIC_ZERO))
    .replace(/[\u06f0-\u06f9]/g, (digit) =>
      String(digit.charCodeAt(0) - EXTENDED_ARABIC_INDIC_ZERO),
    )
    .replace(SEPARATORS, '');
}

export function isWellFormedAccessCode(raw: string): boolean {
  return new RegExp(`^\\d{${String(ACCESS_CODE_LENGTH)}}$`).test(normalizeAccessCode(raw));
}
