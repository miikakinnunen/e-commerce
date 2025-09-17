import { defineStore } from "pinia";
import { loginUser, logoutUser, registerUser, verify2FA, refreshAccessToken as refreshServiceAccessToken } from "../services/authService";
import type { LoginResponse, RegisterPayload } from "../services/authService";

interface User {
  id: number;
  email: string;
  first_name?: string;
  last_name?: string;
}

interface AuthState {
  user: User | null;
  accessToken: string | null;
  twoFAUserId: number | null;
}

export const useAuthStore = defineStore("auth", {
  state: (): AuthState => ({
    user: null,
    accessToken: null,
    twoFAUserId: null,
  }),

  actions: {
    // This action re-establishes a session on app load
    async initializeAuth() {
      // The refresh token is an HTTP-only cookie. We hit the backend to get a new access token.
      try {
        const data = await refreshServiceAccessToken();
        this.accessToken = data.access ?? null;
        this.user = data.user ?? null;
      } catch (error) {
        this.logout();
      }
    },

    async register(payload: RegisterPayload) {
      const result = await registerUser(payload);
      return result;
    },

    async login(email: string, password: string): Promise<{ twoFARequired: boolean }> {
      const data: LoginResponse = await loginUser({ email, password });

      if (data.twofa_required && data.user_id) {
        this.twoFAUserId = data.user_id;
        return { twoFARequired: true };
      }

      this.accessToken = data.access ?? null;
      this.user = data.user ?? null;
      this.twoFAUserId = null;
      return { twoFARequired: false };
    },

    async verify2FA(otp_code: string) {
      if (!this.twoFAUserId) throw new Error("No 2FA flow in progress");

      const data = await verify2FA(this.twoFAUserId, otp_code);

      this.accessToken = data.access ?? null;
      this.user = data.user ?? null;
      this.twoFAUserId = null;
      return data;
    },

    async logout() {
      await logoutUser();
      this.user = null;
      this.accessToken = null;
      this.twoFAUserId = null;
    },
    
    // Action to be called by the API interceptor on a 401 error
    async refreshAccessToken() {
      console.log("calling ref token!")
      const data = await refreshServiceAccessToken();
      this.accessToken = data.access ?? null;
      this.user = data.user ?? null;
    },
  },
});
