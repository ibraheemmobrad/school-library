import { useTranslation } from 'react-i18next';

import { useSession } from '@/features/auth';
import { usePageTitle } from '@/shared/hooks/usePageTitle';
import { PageHeading } from '@/shared/ui';

export function StaffHomePage() {
  const { t } = useTranslation();
  usePageTitle(t('staff.home.title'));
  const user = useSession().data?.user ?? null;

  if (user === null) {
    return null;
  }

  return (
    <div className="space-y-6">
      <PageHeading>{t('staff.home.title')}</PageHeading>
      <p className="text-lg text-slate-700">{t('staff.home.welcome', { name: user.full_name })}</p>
      <p className="text-base text-slate-700">
        {t('staff.home.role', { role: t(`roles.${user.role}`) })}
      </p>
      <section aria-labelledby="capabilities-title" className="space-y-2">
        <h2 id="capabilities-title" className="text-xl font-bold text-slate-900">
          {t('staff.home.capabilitiesTitle')}
        </h2>
        <ul className="list-disc space-y-1 ps-6 text-base text-slate-700">
          {user.capabilities.map((capability) => (
            <li key={capability}>{t(`capabilities.${capability}`)}</li>
          ))}
        </ul>
      </section>
    </div>
  );
}
