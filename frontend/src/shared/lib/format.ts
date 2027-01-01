import i18n from './i18n';

export function formatDateTime(isoDate: string): string {
  return new Intl.DateTimeFormat(i18n.language, { dateStyle: 'long', timeStyle: 'short' }).format(
    new Date(isoDate),
  );
}
