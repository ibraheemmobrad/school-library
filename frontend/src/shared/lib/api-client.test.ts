import { http, HttpResponse } from 'msw';

import { API, errorResponse } from '@/test/msw/handlers';
import { server } from '@/test/msw/server';

import { api } from './api-client';
import { ApiError } from './api-error';

async function captureError(promise: Promise<unknown>): Promise<ApiError> {
  try {
    await promise;
  } catch (error) {
    if (error instanceof ApiError) {
      return error;
    }
    throw error;
  }
  throw new Error('Expected the request to fail');
}

describe('api client', () => {
  it('sends query params and parses JSON', async () => {
    server.use(
      http.get(`${API}/items/`, ({ request }) =>
        HttpResponse.json({ page: new URL(request.url).searchParams.get('page') }),
      ),
    );

    await expect(api.get('/items/', { params: { page: 2, search: undefined } })).resolves.toEqual({
      page: '2',
    });
  });

  it('sends the CSRF token on unsafe requests only', async () => {
    document.cookie = 'csrftoken=token-123';
    const seen: Record<string, string | null> = {};
    server.use(
      http.get(`${API}/items/`, ({ request }) => {
        seen.get = request.headers.get('X-CSRFToken');
        return HttpResponse.json({});
      }),
      http.post(`${API}/items/`, ({ request }) => {
        seen.post = request.headers.get('X-CSRFToken');
        return HttpResponse.json({}, { status: 201 });
      }),
    );

    await api.get('/items/');
    await api.post('/items/', { name: 'x' });

    expect(seen).toEqual({ get: null, post: 'token-123' });
  });

  it('returns undefined for 204 responses', async () => {
    server.use(http.delete(`${API}/items/1/`, () => new HttpResponse(null, { status: 204 })));

    await expect(api.delete('/items/1/')).resolves.toBeUndefined();
  });

  it('normalizes the API error shape into ApiError', async () => {
    server.use(
      http.post(`${API}/items/`, () =>
        errorResponse(422, 'validation_error', { name: ['Required.'] }),
      ),
    );

    const error = await captureError(api.post('/items/', {}));

    expect(error.status).toBe(422);
    expect(error.code).toBe('validation_error');
    expect(error.fieldErrors()).toEqual({ name: ['Required.'] });
  });

  it('reports non-JSON error pages as unexpected responses', async () => {
    server.use(http.get(`${API}/items/`, () => new HttpResponse('<html>', { status: 502 })));

    const error = await captureError(api.get('/items/'));

    expect(error).toMatchObject({ status: 502, code: 'unexpected_response' });
  });

  it('reports network failures as network_error', async () => {
    server.use(http.get(`${API}/items/`, () => HttpResponse.error()));

    const error = await captureError(api.get('/items/'));

    expect(error).toMatchObject({ status: 0, code: 'network_error' });
  });
});
