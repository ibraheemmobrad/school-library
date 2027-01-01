import type { components } from './api.generated';

/** Shorthand for a schema component generated from the backend OpenAPI document. */
export type Schema<Name extends keyof components['schemas']> = components['schemas'][Name];

export interface Paginated<Item> {
  count: number;
  next: string | null;
  previous: string | null;
  results: Item[];
}
