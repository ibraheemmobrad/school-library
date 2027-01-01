import { screen, within } from '@testing-library/react';
import { http, HttpResponse } from 'msw';

import { findAccessibilityViolations } from '@/test/axe';
import {
  API,
  codeHolderSession,
  errorResponse,
  sessionHandler,
  staffSession,
} from '@/test/msw/handlers';
import { server } from '@/test/msw/server';
import { renderApp } from '@/test/render-app';

const codeEntryHeading = { level: 1, name: 'الدخول إلى المكتبة' } as const;
const staffLoginHeading = { level: 1, name: 'دخول الطاقم' } as const;

describe('routing', () => {
  it('sends anonymous visitors from the start page to code entry', async () => {
    const { container } = renderApp('/');

    expect(await screen.findByRole('heading', codeEntryHeading)).toBeInTheDocument();
    expect(document.title).toBe('الدخول إلى المكتبة – المكتبة المدرسية');
    expect(await findAccessibilityViolations(container)).toEqual([]);
  });

  it('sends code holders to the library and staff to their dashboard', async () => {
    server.use(sessionHandler(codeHolderSession));
    const codeHolder = renderApp('/');
    expect(await screen.findByRole('heading', { level: 1, name: 'المكتبة' })).toBeInTheDocument();
    codeHolder.unmount();

    server.use(sessionHandler(staffSession));
    renderApp('/');
    expect(
      await screen.findByRole('heading', { level: 1, name: 'لوحة الطاقم' }),
    ).toBeInTheDocument();
  });

  it('guards the library and the staff area', async () => {
    const library = renderApp('/library');
    expect(await screen.findByRole('heading', codeEntryHeading)).toBeInTheDocument();
    library.unmount();

    server.use(sessionHandler(codeHolderSession));
    renderApp('/staff');
    expect(await screen.findByRole('heading', staffLoginHeading)).toBeInTheDocument();
  });

  it('shows an accessible not-found page for unknown paths', async () => {
    const { container } = renderApp('/no-such-page');

    expect(
      await screen.findByRole('heading', { level: 1, name: 'الصفحة غير موجودة' }),
    ).toBeInTheDocument();
    expect(screen.getByRole('link', { name: 'العودة إلى الصفحة الرئيسية' })).toHaveAttribute(
      'href',
      '/',
    );
    expect(await findAccessibilityViolations(container)).toEqual([]);
  });

  it('offers a retry when the session cannot be loaded', async () => {
    let attempts = 0;
    server.use(
      http.get(`${API}/auth/session/`, () => {
        attempts += 1;
        return attempts === 1
          ? errorResponse(500, 'server_error')
          : HttpResponse.json(staffSession);
      }),
    );
    const { user } = renderApp('/staff');

    const alert = await screen.findByRole('alert');
    await user.click(within(alert).getByRole('button', { name: 'إعادة تحميل الصفحة' }));

    expect(
      await screen.findByRole('heading', { level: 1, name: 'لوحة الطاقم' }),
    ).toBeInTheDocument();
  });
});

describe('layout', () => {
  it('starts with a skip link to the main content and has banner and main landmarks', async () => {
    const { user } = renderApp('/enter');
    await screen.findByRole('heading', codeEntryHeading);

    await user.tab();
    const skipLink = screen.getByRole('link', { name: 'انتقل إلى المحتوى الرئيسي' });
    expect(skipLink).toHaveFocus();
    expect(skipLink).toHaveAttribute('href', '#main-content');
    expect(screen.getByRole('banner')).toBeInTheDocument();
    expect(screen.getByRole('main')).toHaveAttribute('id', 'main-content');
  });

  it('does not move focus for the automatic redirect on first load', async () => {
    const { user } = renderApp('/');
    await screen.findByRole('heading', codeEntryHeading);

    await user.tab();

    expect(screen.getByRole('link', { name: 'انتقل إلى المحتوى الرئيسي' })).toHaveFocus();
  });

  it('keeps focus in place on first load and moves it to the new heading after navigation', async () => {
    const { user } = renderApp('/enter');
    const firstHeading = await screen.findByRole('heading', codeEntryHeading);
    expect(firstHeading).not.toHaveFocus();

    await user.click(screen.getByRole('link', { name: 'هل أنت من طاقم المدرسة؟ دخول الطاقم' }));

    expect(await screen.findByRole('heading', staffLoginHeading)).toHaveFocus();
    expect(document.title).toBe('دخول الطاقم – المكتبة المدرسية');
  });
});
