import { isWellFormedAccessCode, normalizeAccessCode } from './normalize-access-code';

describe('normalizeAccessCode', () => {
  it.each([
    ['0123456789', '0123456789'],
    ['٠١٢٣٤ ٥٦٧٨٩', '0123456789'],
    ['۰۱۲۳۴-۵۶۷۸۹', '0123456789'],
    ['\u200f01234 56789\u200e', '0123456789'],
  ])('normalizes %s', (typed, expected) => {
    expect(normalizeAccessCode(typed)).toBe(expected);
  });

  it.each(['123', 'abcdefghij', '01234567890', ''])('rejects %s', (typed) => {
    expect(isWellFormedAccessCode(typed)).toBe(false);
  });
});
