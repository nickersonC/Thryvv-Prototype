import { requestJson } from "./client.api";

type CompanyRow = {
  id: number;
  name: string;
};

type CompanyListResponse = CompanyRow[] | { results?: CompanyRow[] };

export type CompanyOption = {
  id: number;
  name: string;
};

export type CompanyAuthResponse = {
  token: string;
  company_id: number;
  company_name: string;
};

export const loginWithCredentials = async (
  username: string,
  password: string,
): Promise<{ token: string; user_id: number }> => {
  return requestJson<{ token: string; user_id: number }>("/login/", {
    method: "POST",
    body: { username, password },
    authRequired: false,
    redirectOnAuthError: false,
  });
};

export const getCompanyOptions = async (): Promise<CompanyOption[]> => {
  const payload = await requestJson<CompanyListResponse>("/companies/", {
    authRequired: false,
    redirectOnAuthError: false,
  });

  const rows = Array.isArray(payload) ? payload : payload.results || [];
  return rows.map((row) => ({ id: row.id, name: row.name }));
};

export const generateTokenForCompany = async (
  companyId: number | string,
): Promise<CompanyAuthResponse> => {
  return requestJson<CompanyAuthResponse>(`/companies/${companyId}/generate_token/`, {
    method: "POST",
    authRequired: false,
    redirectOnAuthError: false,
  });
};
