// src/stores/auth.ts
import { defineStore } from "pinia";
import { 
  loginUser, 
  logoutUser, 
  registerUser, 
  verify2FA, 
  refreshAccessToken as refreshServiceAccessToken,
  googleLoginUser,
  enable2FA,
  disable2FA,
  requestPasswordReset,
  confirmPasswordReset,
} from "../services/authService";
import type { LoginResponse, RegisterPayload, TwoFAResponse, TwoFADisableResponse } from "../services/authService";

interface User {
  id: number;
  email: string;
  first_name?: string;
  last_name?: string;
  is_2fa_enabled?: boolean;
  is_superuser?: boolean;
  default_address?: {
    address_line1?: string;
    address_line2?: string;
    city?: string;
    country?: string;
    id?: number;
    is_default?: boolean;
    phone_number?: string;
    postal_code?: string;
    user?: number;
  }
}

interface AuthState {
  user: User | null;
  accessToken: string | null;
  twoFAUserId: number | null;
  initialized: boolean; 
  qr_code: string | null;
  initPromise: Promise<void> | null;
}

export const useAuthStore = defineStore("auth", {
  state: (): AuthState => ({
    user: null,
    accessToken: null,
    twoFAUserId: null,
    initialized: false,
    qr_code: null,
    initPromise: null,
  }),

  actions: {
    async initializeAuth() {
      if (this.initialized) return;

      if (this.initPromise) return this.initPromise;

      this.initPromise = (async () => {
        try {
          const data = await refreshServiceAccessToken();
          this.accessToken = data.access ?? null;
          this.user = data.user ?? null;
        } catch (err) {
          this.user = null;
          this.accessToken = null;
        } finally {
          this.initialized = true;
          this.initPromise = null; 
        }
      })();

      return this.initPromise;
    },

    async register(payload: RegisterPayload) {
      try {
        const data = await registerUser(payload);
        console.log("Registration result:", data);
        this.accessToken = data.access ?? null;
        this.user = data.user ?? null;
        console.log("User after registration:", this.user);
      } catch (err: any) {
        console.error("Registration error:", err);
        throw err;
      }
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

    async requestPasswordReset(email: string) {
      return await requestPasswordReset(email);
    },

    async confirmPasswordReset(uid: string, token: string, new_password: string, confirm_password: string) {
      return await confirmPasswordReset(uid, token, new_password, confirm_password);
    },


    async loginWithGoogle(idToken: string): Promise<{ twoFARequired: boolean }> {
      const data: LoginResponse = await googleLoginUser(idToken);

      if (data.twofa_required && data.user_id) {
        this.twoFAUserId = data.user_id;
        return { twoFARequired: true };
      }
      this.accessToken = data.access ?? null;
      this.user = data.user ?? null;
      this.twoFAUserId = null;
      return { twoFARequired: false };
    },

    async enable2FA(): Promise<TwoFAResponse> {
      try { 
        const data = await enable2FA();
        if (this.user) {
          this.user.is_2fa_enabled = data.twofaenabled
        }
        return data
      } catch (error) {
        throw error
      }
    },

    async disable2FA(): Promise<TwoFADisableResponse> {
      try { 
        const data = await disable2FA();
        if (this.user) {
          this.user.is_2fa_enabled = data.twofaenabled
          this.qr_code = null
        }
        return data
      } catch (error) {
        throw error
      }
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
    if (!this.accessToken || !this.user) {
      this.user = null;
      this.accessToken = null;
      this.twoFAUserId = null;
      return;
    }

    try {
      const res = await logoutUser();
      this.user = null;
      this.accessToken = null;
      this.twoFAUserId = null;
      return res
    } catch (err) {
      this.user = null;
      this.accessToken = null;
      this.twoFAUserId = null;
    }

    
  },

    async refreshAccessToken() {
      try {
        const data = await refreshServiceAccessToken();
        this.accessToken = data.access ?? null;
        this.user = data.user ?? null;
      } catch (err) {
        this.user = null;
        this.accessToken = null;
        this.twoFAUserId = null;
      }
    },
  },
});
