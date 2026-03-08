export type CompanyRow = {
  id: number;
  name: string;
};

export type CompanyListResponse = CompanyRow[] | { results?: CompanyRow[] };

export type CompanyOption = {
  id: number;
  name: string;
};

export type CompanyAuthResponse = {
  token: string;
  company_id: number;
  company_name: string;
};

export type LoginResponse = {
  token: string;
  user_id: number;
};
