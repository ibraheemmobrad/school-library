import { http, HttpResponse } from 'msw';

import type { Schema } from '@/shared/types/api';

export const API = 'http://localhost:3000/api/v1';

export const anonymousSession: Schema<'SessionOutput'> = {
  kind: 'anonymous',
  user: null,
  access_code: null,
};

export const staffSession: Schema<'SessionOutput'> = {
  kind: 'staff',
  user: {
    public_id: '7c6f3a2e-6f0b-4a3e-9d7e-1c2b3a4d5e6f',
    email: 'supervisor@example.com',
    full_name: 'نورة المشرفة',
    role: 'supervisor',
    capabilities: ['edit_lessons', 'manage_access_codes', 'manage_categories', 'publish_lessons'],
  },
  access_code: null,
};

export const codeHolderSession: Schema<'SessionOutput'> = {
  kind: 'code_holder',
  user: null,
  access_code: { label: 'الصف الثالث', expires_at: null },
};

export function errorResponse(
  status: number,
  code: string,
  details: Record<string, string[]> = {},
): HttpResponse<{ error: { code: string; message: string; details: Record<string, string[]> } }> {
  return HttpResponse.json({ error: { code, message: code, details } }, { status });
}

export function sessionHandler(session: Schema<'SessionOutput'>) {
  return http.get(`${API}/auth/session/`, () => HttpResponse.json(session));
}

export const defaultHandlers = [sessionHandler(anonymousSession)];
