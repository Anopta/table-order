import apiClient from "./client";

interface AdminLoginRequest {
  store_id: number;
  username: string;
  password: string;
}

interface TokenResponse {
  access_token: string;
  token_type: string;
  expires_in: number;
}

export const adminLogin = (data: AdminLoginRequest) =>
  apiClient.post<TokenResponse>("/auth/admin/login", data);
