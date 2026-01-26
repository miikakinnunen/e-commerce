<template>
  <main class="login-container flex justify-center items-start min-h-screen p-6 bg-gray-50">
    <div class="w-full max-w-md bg-white shadow-lg rounded-xl p-8">
    <h1 class="text-2xl font-bold mb-8 text-center text-gray-800">
      {{ auth.twoFAUserId ? 'Security Verification' : 'Login' }}
    </h1>

    <div class="flex mb-4 justify-center">
          <button
      @click="goBack"
      class="mb-4 px-3 py-1.5 rounded-lg bg-gray-100 border border-gray-300
             text-sm hover:bg-gray-200 transition
             focus-visible:ring-2 focus-visible:ring-blue-500"
    >
      ← Main Page
    </button>
    </div>

    <section v-if="!auth.user && !auth.twoFAUserId" aria-labelledby="login-form-heading">
      <h2 id="login-form-heading" class="sr-only">Login Form</h2>

      <form class="grid grid-cols-1 gap-4 max-w-md mx-auto" @submit.prevent="handleLogin">
        <label>
          <span class="sr-only">Email address</span>
          <input v-model="email" type="email" placeholder="Email" required
            class="border border-gray-300 rounded w-full p-2 focus:ring-2 focus:ring-blue-500 outline-none" />
        </label>
        <p v-if="errors.email" role="alert" class="text-red-600 text-sm">{{ errors.email }}</p>

        <label>
          <span class="sr-only">Password</span>
          <input v-model="password" type="password" placeholder="Password" required
            class="border border-gray-300 rounded w-full p-2 focus:ring-2 focus:ring-blue-500 outline-none" />
        </label>
        <p v-if="errors.password" role="alert" class="text-red-600 text-sm">{{ errors.password }}</p>

        <button type="submit" class="bg-blue-600 text-white py-2 rounded hover:bg-blue-700 transition">
          Login
        </button>

        <router-link to="/reset-request" class="text-center block text-blue-600 hover:underline text-sm">
          Forgot password?
        </router-link>
      </form>

      <div class="divider flex justify-center m-6 font-semibold text-gray-400" aria-hidden="true">OR</div>

      <section class="flex justify-center mb-6">
        <GoogleLogin :callback="handleGoogleLogin" />
      </section>
    </section>

    <section v-else-if="auth.twoFAUserId && !auth.user" aria-labelledby="twofa-login-heading" class="max-w-md mx-auto">
      <div class="bg-white shadow-lg rounded-xl p-6 border border-gray-100 text-center">
        <h2 id="twofa-login-heading" class="text-lg font-semibold mb-4">Two-Factor Authentication</h2>
        <p class="mb-4 text-gray-700 text-sm">Enter the 6-digit code from your authenticator app</p>

        <label for="otp-input" class="sr-only">Two-Factor Authentication Code</label>
        <input id="otp-input" v-model="otp" placeholder="123456" 
          class="border rounded p-3 w-full text-center text-xl tracking-widest focus:ring-2 focus:ring-blue-500 outline-none"
          type="text" inputmode="numeric" maxlength="6" pattern="\d{6}" required />

        <button @click="handle2FA" class="mt-4 w-full bg-blue-600 text-white py-2 rounded hover:bg-blue-700 transition">
          Verify Code
        </button>
      </div>
    </section>

    <section v-else-if="auth.user" aria-labelledby="user-info-heading" class="text-center">
      <h2 id="user-info-heading" class="text-xl font-bold mb-4">Welcome, {{ auth.user.email }}</h2>
      <div class="flex justify-center gap-4">
        <button @click="handleLogout" class="bg-gray-200 py-2 px-4 rounded hover:bg-gray-300 transition">
          Logout
        </button>
        
      </div>
    </section>

    <div class="max-w-md mx-auto mt-6 text-center">
      <p v-if="error" role="alert" class="text-red-600 font-semibold">{{ error }}</p>
      <p v-if="success" role="status" class="text-green-600 font-semibold">{{ success }}</p>
    </div>
    </div>
  </main>
</template>

<script setup lang="ts">
import { ref, onMounted, reactive } from "vue";
import { useAuthStore } from "../stores/auth";
import { GoogleLogin } from "vue3-google-login";
import { useRouter } from "vue-router";
import { useCartStore } from "../stores/cart";


const auth = useAuthStore();
const cart = useCartStore();
const router = useRouter();

const email = ref("");
const password = ref("");

const error = ref("");
const success = ref("");
// 2FA
const otp = ref("");
const twofamessage = ref("");
const qrCode = ref("");


// On page load, initialize auth (refresh token if cookie exists)
onMounted(async () => {
  await auth.initializeAuth();
  auth.twoFAUserId = null;
});

const errors = reactive<{ email?: string; password?: string }>({});

function goBack() {
  router.push("/");
}

function validate() {
  errors.email = "";
  errors.password = "";

  if (!email.value) {
    errors.email = "Email is required";
  } else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email.value)) {
    errors.email = "Invalid email format";
  }

  if (!password.value) {
    errors.password = "Password is required";
  } else if (password.value.length < 8) {
    errors.password = "Password must be at least 8 characters";
  }

  return !errors.email && !errors.password;
}

// Login action
const handleLogin = async () => {
  if (!validate()) return;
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

      cart.cartloaded = false
      router.push("/");
    }
  } catch (err: any) {
    error.value = err.response?.data?.detail || err.response?.data?.error || err.message || "Login failed.";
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
      cart.cartloaded = false
      router.push("/");
    }
  } catch (err) {
    console.error("Google login failed", err);
  }
}

// Enable 2FA
const handleShow2FA = async () => {
  //error.value = "";
  //success.value = "";
  try {
    const response = await auth.enable2FA();
    qrCode.value = response.qr_code;
    twofamessage.value = response.message;
  } catch (err: any) {
    error.value = err.response?.data?.detail || err.response?.data?.error || err.message || "2FA request error";
  }
}

// Disable 2FA
const handleDisable2FA = async () => {
  error.value = "";
  success.value = "";
  try {
    const response = await auth.disable2FA();
    
    twofamessage.value = response.message;
    qrCode.value = "";
  } catch (err: any) {
    error.value = err.response?.data?.detail || err.response?.data?.error || err.message || "2FA disable error";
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

    router.push("/");
  } catch (err: any) {
    console.log(err)
    error.value = err.response?.data?.error || err.error || err.message || "Invalid OTP";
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
