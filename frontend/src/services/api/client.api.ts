const API_URL =
  (import.meta as ImportMeta & { env?: Record<string, string> }).env
    ?.VITE_API_URL || "http://127.0.0.1:8000/api";

type Primitive = string | number | boolean;
type QueryValue = Primitive | null | undefined;
type QueryParams = Record<string, QueryValue>;

type RequestOptions = {
  method?: "GET" | "POST";
  params?: QueryParams;
  body?: unknown;
  authRequired?: boolean;
  includeAuthHeader?: boolean;
  redirectOnAuthError?: boolean;
};

const parseJson = async (response: Response) => {
  try {
    return await response.json();
  } catch {
    return null;
  }
};

const getToken = () => localStorage.getItem("token");

export const clearAuthSession = () => {
  localStorage.removeItem("token");
  localStorage.removeItem("companyId");
  localStorage.removeItem("companyName");
};

const buildUrl = (path: string, params?: QueryParams) => {
  const normalizedPath = path.startsWith("/") ? path : `/${path}`;
  const url = new URL(`${API_URL}${normalizedPath}`);

  if (params) {
    for (const [key, value] of Object.entries(params)) {
      if (value !== undefined && value !== null) {
        url.searchParams.set(key, String(value));
      }
    }
  }

  return url.toString();
};

export const requestJson = async <T>(
  path: string,
  options: RequestOptions = {},
): Promise<T> => {
  const {
    method = "GET",
    params,
    body,
    authRequired = true,
    includeAuthHeader = authRequired,
    redirectOnAuthError = true,
  } = options;

  const token = getToken();
  if (authRequired && !token) {
    throw new Error("No authentication token found");
  }

  const headers: Record<string, string> = {
    "Content-Type": "application/json",
  };

  if (includeAuthHeader && token) {
    headers.Authorization = `Token ${token}`;
  }

  const response = await fetch(buildUrl(path, params), {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined,
  });

  const payload = await parseJson(response);

  if (!response.ok) {
    const message =
      payload?.error ||
      payload?.detail ||
      payload?.message ||
      `Request failed (${response.status})`;

    if (authRequired && (response.status === 401 || response.status === 403)) {
      clearAuthSession();
      if (redirectOnAuthError && window.location.pathname !== "/login") {
        window.location.replace("/login");
      }
    }

    throw new Error(String(message));
  }

  return payload as T;
};

export { API_URL };
