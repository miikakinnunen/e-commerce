<template>
  <div v-if="!auth.user" class="register">
    <h2>Register</h2>
    <form @submit.prevent="handleSubmit">
      <input v-model="email" type="email" placeholder="Email" required />
      <input v-model="password" type="password" placeholder="Password" required />
      <input v-model="password2" type="password" placeholder="Confirm Password" required />
      <input v-model="firstName" placeholder="First Name (optional)" />
      <input v-model="lastName" placeholder="Last Name (optional)" />

      <!-- reCAPTCHA v2 -->
      <RecaptchaV2
        @widget-id="handleWidgetId"
        @load-callback="onVerify"
        @expired-callback="onExpire"
      />

      <button type="submit">Sign Up</button>

      <div class="divider">OR authenticate and registrate with Google OAuth</div>
      <GoogleLogin :callback="handleGoogleLogin" />
    </form>

    <p v-if="error" class="error">{{ error }}</p>
    <p v-if="success" class="success">{{ success }}</p>
  </div>
  <div v-if="auth.user">
    <h2>User already registered</h2>
  </div>
</template>

<script setup lang="ts">
import { ref } from "vue";
import { useAuthStore } from "../stores/auth";
import { RecaptchaV2, useRecaptcha } from "vue3-recaptcha-v2";
import { useRouter } from "vue-router";

// Pinia auth store
const auth = useAuthStore();

const router = useRouter();
// Form fields
const email = ref("");
const password = ref("");
const password2 = ref("");
const firstName = ref("");
const lastName = ref("");
const error = ref("");
const success = ref("");

// reCAPTCHA
const recaptchaToken = ref("");
const widgetId = ref<number | null>(null);
const { handleGetResponse } = useRecaptcha();

// Use your VITE variable for site key
//const siteKey = import.meta.env.VITE_RECAPTCHA_SITE_KEY;

// Called when widget is created
const handleWidgetId = (id: number) => {
  widgetId.value = id;
};

// Called when reCAPTCHA is successfully completed
const onVerify = () => {
  if (widgetId.value !== null) {
    recaptchaToken.value = handleGetResponse(widgetId.value);
  }
};

// Called when reCAPTCHA expires
const onExpire = () => {
  recaptchaToken.value = "";
};

// Submit handler
const handleSubmit = async () => {
  try {
    error.value = "";
    success.value = "";

    if (!recaptchaToken.value) {
      error.value = "Please complete the reCAPTCHA.";
      return;
    }

    if (password.value !== password2.value) {
      error.value = "Passwords do not match.";
      return;
    }

    const result = await auth.register({
      email: email.value,
      password: password.value,
      password2: password2.value,
      first_name: firstName.value,
      last_name: lastName.value,
      recaptcha: recaptchaToken.value,
    });

    success.value = result.message || "Registration successful! You can now log in.";
  } catch (err: any) {
    error.value = err.response?.data?.error || "Registration failed";
  }
};

async function handleGoogleLogin(response: any) {
  error.value = "";
  success.value = "";
  try {
    const idToken = response.credential;
    const result = await auth.loginWithGoogle(idToken);
    if (result.twoFARequired) {
      success.value = "2FA is required. Please check your authenticator app.";
    } else {
      success.value = `Login successful! Welcome ${auth.user?.email}`;
      // Clear form
      email.value = "";
      password.value = "";

      router.push("/");
    }
  } catch (err) {
    console.error("Google login failed", err);
  }
}
</script>

<style scoped>
.error {
  color: red;
}
.success {
  color: green;
}
</style>
