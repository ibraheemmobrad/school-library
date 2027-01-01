import { screen } from '@testing-library/react';
import { http, HttpResponse } from 'msw';

import { findAccessibilityViolations } from '@/test/axe';
import {
  anonymousSession,
  API,
  errorResponse,
  sessionHandler,
  staffSession,
} from '@/test/msw/handlers';
import { server } from '@/test/msw/server';
import { renderApp } from '@/test/render-app';

async function renderStaffLogin() {
  const view = renderApp('/staff/login');
  await screen.findByRole('heading', { level: 1, name: 'دخول الطاقم' });
  return view;
}

function emailInput() {
  return screen.getByRole('textbox', { name: /البريد الإلكتروني/ });
}

function passwordInput() {
  return screen.getByLabelText(/كلمة المرور/);
}

describe('staff login', () => {
  it('has labelled fields with autocomplete hints and no accessibility violations', async () => {
    const { container } = await renderStaffLogin();

    expect(emailInput()).toHaveAttribute('autocomplete', 'username');
    expect(passwordInput()).toHaveAttribute('autocomplete', 'current-password');
    expect(await findAccessibilityViolations(container)).toEqual([]);
  });

  it('lists every field error in the summary', async () => {
    const { user } = await renderStaffLogin();

    await user.click(screen.getByRole('button', { name: 'تسجيل الدخول' }));

    expect(screen.getByRole('link', { name: 'اكتب البريد الإلكتروني.' })).toBeInTheDocument();
    expect(screen.getByRole('link', { name: 'اكتب كلمة المرور.' })).toBeInTheDocument();

    await user.type(emailInput(), 'not-an-email');
    await user.click(screen.getByRole('button', { name: 'تسجيل الدخول' }));
    expect(emailInput()).toHaveAccessibleDescription(/^اكتب بريدًا إلكترونيًا صحيحًا/);
  });

  it('signs in, shows the dashboard for the role, and returns to code entry on logout', async () => {
    let sentBody: unknown;
    server.use(
      http.post(`${API}/auth/login/`, async ({ request }) => {
        sentBody = await request.json();
        server.use(sessionHandler(staffSession));
        return HttpResponse.json(staffSession);
      }),
      http.post(`${API}/auth/logout/`, () => {
        server.use(sessionHandler(anonymousSession));
        return new HttpResponse(null, { status: 204 });
      }),
    );
    const { user, container } = await renderStaffLogin();

    await user.type(emailInput(), ' supervisor@example.com ');
    await user.type(passwordInput(), 'correct horse');
    await user.click(screen.getByRole('button', { name: 'تسجيل الدخول' }));

    expect(await screen.findByRole('heading', { level: 1, name: 'لوحة الطاقم' })).toHaveFocus();
    expect(sentBody).toEqual({ email: 'supervisor@example.com', password: 'correct horse' });
    expect(screen.getByText('الدور: مشرف')).toBeInTheDocument();
    expect(screen.getByRole('list')).toHaveTextContent('إدارة رموز الدخول');
    expect(screen.getByText('مسجّل الدخول باسم نورة المشرفة')).toBeInTheDocument();
    expect(await findAccessibilityViolations(container)).toEqual([]);

    await user.click(screen.getByRole('button', { name: 'تسجيل الخروج' }));

    expect(
      await screen.findByRole('heading', { level: 1, name: 'الدخول إلى المكتبة' }),
    ).toBeInTheDocument();
  });

  it('announces wrong credentials without revealing which field was wrong', async () => {
    server.use(http.post(`${API}/auth/login/`, () => errorResponse(400, 'invalid_credentials')));
    const { user } = await renderStaffLogin();

    await user.type(emailInput(), 'supervisor@example.com');
    await user.type(passwordInput(), 'wrong password');
    await user.click(screen.getByRole('button', { name: 'تسجيل الدخول' }));

    expect(await screen.findByRole('alert')).toHaveTextContent(
      'البريد الإلكتروني أو كلمة المرور غير صحيحة.',
    );
    expect(emailInput()).toBeValid();
  });

  it('sends signed-in staff straight to the dashboard', async () => {
    server.use(sessionHandler(staffSession));
    renderApp('/staff/login');

    expect(
      await screen.findByRole('heading', { level: 1, name: 'لوحة الطاقم' }),
    ).toBeInTheDocument();
  });
});
