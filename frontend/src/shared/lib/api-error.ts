export type ApiErrorDetails = Record<string, unknown>;

/** Every failed API call is normalized into this error (see docs/decisions/0007). */
export class ApiError extends Error {
  readonly status: number;
  readonly code: string;
  readonly details: ApiErrorDetails;

  constructor({
    status,
    code,
    message,
    details = {},
  }: {
    status: number;
    code: string;
    message: string;
    details?: ApiErrorDetails;
  }) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
    this.code = code;
    this.details = details;
  }

  /** Field messages from a 422 response, e.g. `{ email: ['Enter a valid email.'] }`. */
  fieldErrors(): Record<string, string[]> {
    const result: Record<string, string[]> = {};
    for (const [field, messages] of Object.entries(this.details)) {
      if (Array.isArray(messages)) {
        result[field] = messages.filter(
          (message): message is string => typeof message === 'string',
        );
      }
    }
    return result;
  }
}

export function isApiError(error: unknown): error is ApiError {
  return error instanceof ApiError;
}
