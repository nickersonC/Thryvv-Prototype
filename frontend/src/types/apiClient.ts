export type Primitive = string | number | boolean;
export type QueryValue = Primitive | null | undefined;
export type QueryParams = Record<string, QueryValue>;

export type RequestOptions = {
  method?: "GET" | "POST";
  params?: QueryParams;
  body?: unknown;
  authRequired?: boolean;
  includeAuthHeader?: boolean;
  redirectOnAuthError?: boolean;
};
