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
  user?: {
    id: number;
    email: string;
    first_name?: string;
    last_name?: string;
    is_2fa_enabled?: boolean;
    is_superuser?: boolean;
  };
  twofa_required?: boolean;
  user_id?: number;
}

export interface TwoFAResponse {
  message: string;
  qr_code: string;
  twofaenabled: boolean;
}

export interface TwoFADisableResponse {
  message: string;
  twofaenabled: boolean;
}

export interface UserAddress {
  id: number;
  address_line1?: string;
  address_line2?: string;
  city?: string;
  postal_code?: string;
  country?: string;
  phone_number?: string;
  is_default: boolean;
}

// Register
export async function registerUser(payload: RegisterPayload): Promise<RegisterResponse> {
  const response = await api.post("/users/register/", payload, { withCredentials: true });
  return response.data;
}

// Login
export async function loginUser(payload: LoginPayload): Promise<LoginResponse> {
  const response = await api.post("/users/login/", payload, { withCredentials: true });
  return response.data;
}

// Enable 2FA
export async function enable2FA(): Promise<TwoFAResponse> {
  const response = await api.post("/users/2fa/enable/", null, { withCredentials: true });
  return response.data;
}

export async function disable2FA(): Promise<TwoFADisableResponse> {
  const response = await api.post("/users/2fa/disable/", null, { withCredentials: true });
  return response.data;
}

// 2FA verification
export async function verify2FA(user_id: number, otp_code: string): Promise<LoginResponse> {
  const response = await api.post("/users/2fa/verify/", { user_id, otp_code }, { withCredentials: true });
  return response.data;
}

// Logout
export async function logoutUser(): Promise<void> {
  await api.post("/users/logout/", null, { withCredentials: true });
}

// Refresh access token (cookie-based)
export async function refreshAccessToken(): Promise<{ access: string; user: any }> {
  const response = await api.post("/users/token/refresh/", null, { withCredentials: true });
  return response.data;
}

// Login / Register with google oauth
export async function googleLoginUser(idToken: string) {
  const response = await api.post("/users/google-oauth/", { id_token: idToken });
  return response.data;
}

// Request password reset
export async function requestPasswordReset(email: string) {
  const response = await api.post("/users/password-reset/", { email });
  return response.data;
}

// confirm password reset
export async function confirmPasswordReset(uid: string, token: string, newPassword: string, confirmPassword: string) {
  const response = await api.post("/users/password-reset/confirm/", {
    uid,
    token,
    new_password: newPassword,
    confirm_password: confirmPassword,
  });
  return response.data;
}

export async function fetchUserAddress() {
  const response = await api.get("/user/address/");
  return response.data;
}