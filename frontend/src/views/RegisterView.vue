<template>
  <div class="register">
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
    </form>

    <p v-if="error" class="error">{{ error }}</p>
    <p v-if="success" class="success">{{ success }}</p>
  </div>
</template>

<script setup lang="ts">
import { ref } from "vue";
import { useAuthStore } from "../stores/auth";
import { RecaptchaV2, useRecaptcha } from "vue3-recaptcha-v2";

// Pinia auth store
const auth = useAuthStore();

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
</script>

<style scoped>
.error {
  color: red;
}
.success {
  color: green;
}
</style>
