<template>
  <div class="login-container">
    <h2 v-if="!auth.user">Login</h2>

    <!-- Show form only if user is not logged in -->
    <form v-if="!auth.user" @submit.prevent="handleLogin">
      <input v-model="email" type="email" placeholder="Email" required />
      <input v-model="password" type="password" placeholder="Password" required />
      <button type="submit">Login</button>
    </form>

    <div class="divider">OR</div>

    <!-- Google login button -->
    <GoogleLogin :callback="handleGoogleLogin" />

    <!-- 2FA input -->
    <div v-if="auth.twoFAUserId">
      <h3>Enter 2FA Code</h3>
      <input v-model="otp" placeholder="123456" />
      <button @click="handle2FA">Verify</button>
    </div>

    <!-- Show user info if logged in -->
    <div v-if="auth.user">
      <p>User <strong>{{ auth.user.email }}</strong> logged in.</p>
      <button @click="handleLogout">Logout</button>
    </div>

    <!-- Feedback messages -->
    <p v-if="error" class="error">{{ error }}</p>
    <p v-if="success" class="success">{{ success }}</p>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from "vue";
import { useAuthStore } from "../stores/auth";
import { GoogleLogin } from "vue3-google-login";

const auth = useAuthStore();

const email = ref("");
const password = ref("");
const otp = ref("");
const error = ref("");
const success = ref("");

// On page load, initialize auth (refresh token if cookie exists)
onMounted(async () => {
  await auth.initializeAuth();
});

// Login action
const handleLogin = async () => {
  error.value = "";
  success.value = "";
  try {
    const result = await auth.login(email.value, password.value);

    if (result.twoFARequired) {
      success.value = "2FA is required. Please check your authenticator app.";
    } else {
      success.value = `Login successful! Welcome ${auth.user?.email}`;
      // Clear form
      email.value = "";
      password.value = "";
    }
  } catch (err: any) {
    error.value = err.response?.data?.detail || err.message || "Login failed.";
  }
};

async function handleGoogleLogin(response: any) {
  try {
    const idToken = response.credential;
    await auth.loginWithGoogle(idToken);
  } catch (err) {
    console.error("Google login failed", err);
  }
}

// 2FA verification
const handle2FA = async () => {
  error.value = "";
  success.value = "";
  try {
    await auth.verify2FA(otp.value);
    success.value = `2FA successful! Welcome ${auth.user?.email}`;
    otp.value = "";
  } catch (err: any) {
    error.value = err.response?.data?.detail || err.message || "Invalid OTP";
  }
};

// Logout
const handleLogout = async () => {
  await auth.logout();
  success.value = "Logged out successfully.";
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
