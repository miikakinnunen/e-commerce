// src/stores/auth.ts
import { defineStore } from "pinia";
import { 
  loginUser, 
  logoutUser, 
  registerUser, 
  verify2FA, 
  refreshAccessToken as refreshServiceAccessToken,
  googleLoginUser
} from "../services/authService";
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
  initialized: boolean; // prevent repeated refresh calls
}

export const useAuthStore = defineStore("auth", {
  state: (): AuthState => ({
    user: null,
    accessToken: null,
    twoFAUserId: null,
    initialized: false,
  }),

  actions: {
    // Call this once on app startup
    async initializeAuth() {
      if (this.initialized) return; // prevent hammering
      this.initialized = true;

      try {
        const data = await refreshServiceAccessToken();
        this.accessToken = data.access ?? null;
        this.user = data.user ?? null;
      } catch (err) {
        this.user = null;
        this.accessToken = null;
      }
    },

    async register(payload: RegisterPayload) {
      const result = await registerUser(payload);
      return result;
    },

    async login(email: string, password: string): Promise<{ twoFARequired: boolean }> {
      const data: LoginResponse = await loginUser({ email, password });
      console.log("data:", data)

      if (data.twofa_required && data.user_id) {
        this.twoFAUserId = data.user_id;
        return { twoFARequired: true };
      }

      this.accessToken = data.access ?? null;
      this.user = data.user ?? null;
      this.twoFAUserId = null;
      return { twoFARequired: false };
    },

  
    async loginWithGoogle(idToken: string) {
      const data: LoginResponse = await googleLoginUser(idToken);

      if (data.twofa_required && data.user_id) {
        this.twoFAUserId = data.user_id;
        return { twoFARequired: true };
      }

      this.accessToken = data.access ?? null;
      this.user = data.user ?? null;
      this.twoFAUserId = null;
      return data;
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

    // Call once on 401 from API interceptor
    async refreshAccessToken() {
      try {
        const data = await refreshServiceAccessToken();
        this.accessToken = data.access ?? null;
        this.user = data.user ?? null;
        console.log("data:", data)
      } catch (err) {
        console.log("loggingout")
        this.logout();
      }
    },
  },
});
