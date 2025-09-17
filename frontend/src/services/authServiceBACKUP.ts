import api from "./api";

export interface RegisterPayload {
  email: string;
  password: string;
  password2: string;
  first_name?: string;
  last_name?: string;
  recaptcha: string;
}

export interface RegisterResponse {
  message: string;
}

export interface LoginPayload {
  email: string;
  password: string;
}

export interface LoginResponse {
  access?: string;
  refresh?: string; // Note: In this architecture, the backend sends this as an HTTP-only cookie.
  user?: {
    id: number;
    email: string;
    first_name?: string;
    last_name?: string;
  };
  twofa_required?: boolean;
  user_id?: number;
}

export async function registerUser(payload: RegisterPayload): Promise<RegisterResponse> {
  const response = await api.post("/users/register/", payload);
  return response.data;
}

export async function loginUser(payload: LoginPayload): Promise<LoginResponse> {
  const response = await api.post("/users/login/", payload);
  return response.data;
}

export async function verify2FA(user_id: number, otp_code: string): Promise<LoginResponse> {
  const response = await api.post("/users/2fa/verify/", { user_id, otp_code });
  return response.data;
}

export async function logoutUser(): Promise<void> {
  await api.post("/users/logout/");
}

export async function refreshAccessToken() {
  const response = await api.post("/users/token/refresh/", null, {
    withCredentials: true, // important to send cookies
  });
  return response.data; // { access, user }
}
