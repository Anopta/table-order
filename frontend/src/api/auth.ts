import apiClient from "./client";

interface TableLoginRequest {
  store_id: number;
  table_number: number;
  password: string;
}

interface TokenResponse {
  access_token: string;
  token_type: string;
  expires_in: number;
}

interface TokenVerifyResponse {
  valid: boolean;
  role: string | null;
  store_id: number | null;
}

export const tableLogin = (data: TableLoginRequest) =>
  apiClient.post<TokenResponse>("/auth/table/login", data);

export const verifyToken = () =>
  apiClient.post<TokenVerifyResponse>("/auth/token/verify");
