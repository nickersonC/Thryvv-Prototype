import { requestJson } from "./client.api";
import {
  CompanyAuthResponse,
  CompanyListResponse,
  CompanyOption,
  LoginResponse,
} from "../../types/auth";

export const loginWithCredentials = async (
  username: string,
  password: string,
): Promise<LoginResponse> => {
  return requestJson<LoginResponse>("/login/", {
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
  return requestJson<CompanyAuthResponse>(
    `/companies/${companyId}/generate_token/`,
    {
      method: "POST",
      authRequired: false,
      redirectOnAuthError: false,
    },
  );
};
