<template>
  <div class="login-container">
    <h2>Login</h2>
    <form @submit.prevent="handleLogin">
      <input v-model="email" type="email" placeholder="Email" required />
      <input v-model="password" type="password" placeholder="Password" required />
      <button type="submit">Login</button>
    </form>

    <div v-if="auth.twoFAUserId">
      <h3>Enter 2FA Code</h3>
      <input v-model="otp" placeholder="123456" />
      <button @click="handle2FA">Verify</button>
    </div>

    <p v-if="error" class="error">{{ error }}</p>
    <p v-if="success" class="success">{{ success }}</p>
  </div>
</template>

<script setup lang="ts">
import { ref } from "vue";
import { useAuthStore } from "../stores/auth";

const auth = useAuthStore();
const email = ref("");
const password = ref("");
const otp = ref("");
const error = ref("");
const success = ref("");

const handleLogin = async () => {
  try {
    error.value = "";
    success.value = "";
    const result = await auth.login(email.value, password.value);

    if (result.twoFARequired) {
      success.value = `2FA is required. Please check your app.`;
    } else {
      success.value = "Login successful!";
    }
  } catch (err: any) {
    error.value = err.message || "Login failed.";
  }
};

const handle2FA = async () => {
  try {
    error.value = "";
    await auth.verify2FA(otp.value);
    success.value = "2FA successful, logged in!";
  } catch (err: any) {
    error.value = err.message || "Invalid OTP";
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
