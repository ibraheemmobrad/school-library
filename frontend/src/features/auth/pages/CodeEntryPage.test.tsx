import { screen, within } from '@testing-library/react';
import { http, HttpResponse } from 'msw';

import { findAccessibilityViolations } from '@/test/axe';
import {
  anonymousSession,
  API,
  codeHolderSession,
  errorResponse,
  sessionHandler,
} from '@/test/msw/handlers';
import { server } from '@/test/msw/server';
import { renderApp } from '@/test/render-app';

const codeField = { name: /رمز الدخول/ } as const;
const submitButton = { name: 'دخول' } as const;

async function renderCodeEntry() {
  const view = renderApp('/enter');
  await screen.findByRole('heading', { level: 1, name: 'الدخول إلى المكتبة' });
  return view;
}

describe('code entry', () => {
  it('has a labelled, described code field and no accessibility violations', async () => {
    const { container } = await renderCodeEntry();

    const input = screen.getByRole('textbox', codeField);
    expect(input).toBeRequired();
    expect(input).toHaveAccessibleDescription(/10 أرقام/);
    expect(await findAccessibilityViolations(container)).toEqual([]);
  });

  it('validates before sending and focuses a linked error summary', async () => {
    let requests = 0;
    server.use(
      http.post(`${API}/auth/code-login/`, () => {
        requests += 1;
        return HttpResponse.json(codeHolderSession);
      }),
    );
    const { user, container } = await renderCodeEntry();

    await user.click(screen.getByRole('button', submitButton));

    const summary = screen.getByRole('heading', { name: /يوجد خطأ في النموذج/ }).parentElement;
    expect(summary).toHaveFocus();
    const input = screen.getByRole('textbox', codeField);
    expect(input).toBeInvalid();
    expect(input).toHaveAccessibleDescription(/^اكتب رمز الدخول\./);

    await user.type(input, '12345');
    await user.click(screen.getByRole('button', submitButton));
    expect(input).toHaveAccessibleDescription(/^رمز الدخول يجب أن يكون 10 أرقام\./);

    await user.click(within(summary as HTMLElement).getByRole('link'));
    expect(input).toHaveFocus();
    expect(requests).toBe(0);
    expect(await findAccessibilityViolations(container)).toEqual([]);
  });

  it('accepts Arabic-Indic digits, sends the normalized code and opens the library', async () => {
    let sentBody: unknown;
    server.use(
      http.post(`${API}/auth/code-login/`, async ({ request }) => {
        sentBody = await request.json();
        return HttpResponse.json(codeHolderSession);
      }),
    );
    const { user } = await renderCodeEntry();

    await user.type(screen.getByRole('textbox', codeField), '٠١٢٣٤ ٥٦٧٨٩');
    await user.click(screen.getByRole('button', submitButton));

    expect(await screen.findByRole('heading', { level: 1, name: 'المكتبة' })).toHaveFocus();
    expect(sentBody).toEqual({ code: '0123456789' });
    expect(screen.getByText('دخول برمز: الصف الثالث')).toBeInTheDocument();
  });

  it.each([
    [400, 'invalid_code', /رمز الدخول غير صحيح/],
    [429, 'throttled', /محاولات كثيرة/],
    [500, 'server_error', /حدث خطأ غير متوقع/],
  ])('announces a %s %s response', async (status, code, message) => {
    server.use(http.post(`${API}/auth/code-login/`, () => errorResponse(status, code)));
    const { user } = await renderCodeEntry();

    await user.type(screen.getByRole('textbox', codeField), '0123456789');
    await user.click(screen.getByRole('button', submitButton));

    expect(await screen.findByRole('alert')).toHaveTextContent(message);
  });

  it('shows server field errors on the field', async () => {
    server.use(
      http.post(`${API}/auth/code-login/`, () =>
        errorResponse(422, 'validation_error', { code: ['The code must be 10 digits.'] }),
      ),
    );
    const { user } = await renderCodeEntry();

    await user.type(screen.getByRole('textbox', codeField), '0123456789');
    await user.click(screen.getByRole('button', submitButton));

    expect(await screen.findByText('The code must be 10 digits.', { selector: 'p' })).toBeVisible();
    expect(screen.queryByRole('alert')).not.toBeInTheDocument();
  });

  it('logs out back to code entry', async () => {
    server.use(
      sessionHandler(codeHolderSession),
      http.post(`${API}/auth/logout/`, () => {
        server.use(sessionHandler(anonymousSession));
        return new HttpResponse(null, { status: 204 });
      }),
    );
    const { user } = renderApp('/library');
    await screen.findByRole('heading', { level: 1, name: 'المكتبة' });

    await user.click(screen.getByRole('button', { name: 'تسجيل الخروج' }));

    expect(
      await screen.findByRole('heading', { level: 1, name: 'الدخول إلى المكتبة' }),
    ).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: 'تسجيل الخروج' })).not.toBeInTheDocument();
  });

  it('tells the user when logout fails and keeps them signed in', async () => {
    server.use(
      sessionHandler(codeHolderSession),
      http.post(`${API}/auth/logout/`, () => HttpResponse.error()),
    );
    const { user } = renderApp('/library');
    await screen.findByRole('heading', { level: 1, name: 'المكتبة' });

    await user.click(screen.getByRole('button', { name: 'تسجيل الخروج' }));

    expect(await screen.findByRole('alert')).toHaveTextContent('تعذّر تسجيل الخروج');
    expect(screen.getByRole('heading', { level: 1, name: 'المكتبة' })).toBeInTheDocument();
  });

  it('treats an already expired session as logged out', async () => {
    server.use(
      sessionHandler(codeHolderSession),
      http.post(`${API}/auth/logout/`, () => {
        server.use(sessionHandler(anonymousSession));
        return errorResponse(401, 'not_authenticated');
      }),
    );
    const { user } = renderApp('/library');
    await screen.findByRole('heading', { level: 1, name: 'المكتبة' });

    await user.click(screen.getByRole('button', { name: 'تسجيل الخروج' }));

    expect(
      await screen.findByRole('heading', { level: 1, name: 'الدخول إلى المكتبة' }),
    ).toBeInTheDocument();
    expect(screen.queryByRole('alert')).not.toBeInTheDocument();
  });
});
