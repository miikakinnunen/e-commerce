<template>
  <div v-if="!auth.user" class="register m-20">
    <h2 class="flex justify-center text-3xl font-bold mb-4">Register</h2>
    <div class="form-container flex justify-center m-8">
      <form class="w-2/7 grid grid-cols-1 gap-2" @submit.prevent="handleSubmit">
      <input class="border border-gray-300 rounded w-full p-2 focus:ring-2 focus:ring-blue-500 focus:outline-none" v-model="email" type="email" placeholder="Email" required />
      <p v-if="errors.email" class="error">{{ errors.email }}</p>

      <input class="border border-gray-300 rounded w-full p-2 focus:ring-2 focus:ring-blue-500 focus:outline-none" v-model="password" type="password" placeholder="Password" required />
      <p v-if="errors.password" class="error">{{ errors.password }}</p>

      <input class="border border-gray-300 rounded w-full p-2 focus:ring-2 focus:ring-blue-500 focus:outline-none" v-model="password2" type="password" placeholder="Confirm Password" required />
      <p v-if="errors.password2" class="error">{{ errors.password2 }}</p>

      <input class="border border-gray-300 rounded w-full p-2 focus:ring-2 focus:ring-blue-500 focus:outline-none" v-model="firstName" placeholder="First Name (optional)" />
      <input class="border border-gray-300 rounded w-full p-2 focus:ring-2 focus:ring-blue-500 focus:outline-none" v-model="lastName" placeholder="Last Name (optional)" />

      <!-- reCAPTCHA v2 -->
      <div class="flex justify-center m-4">
        <RecaptchaV2
        @widget-id="handleWidgetId"
        @load-callback="onVerify"
        @expired-callback="onExpire"
      />
      </div>
      <p v-if="errors.recaptcha" class="error">{{ errors.recaptcha }}</p>

      <button class=" bg-blue-600 text-white py-2 rounded hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"  type="submit">Sign Up</button>

      <div class="divider flex justify-center m-2 font-bold">OR</div>

      <div class="flex justify-center font-semibold">
        Authenticate with Google
      </div>

      <div class="flex justify-center">
        <GoogleLogin :callback="handleGoogleLogin" />
      </div>
      
    </form>
    </div>

    <p v-if="error" class="error">{{ error }}</p>
    <p v-if="success" class="success">{{ success }}</p>
    <div v-if ="registersuccess">
      <router-link to="/login">Log in</router-link>
    </div>
  </div>
  <div v-if="auth.user">
    <h2>User already registered</h2>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from "vue";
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
const registersuccess = ref(false)
const errors = reactive<{ email?: string; password?: string; password2?: string; recaptcha?: string;}>({});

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

  if (recaptchaToken.value) {
    errors.recaptcha = undefined;
  }
};

// Called when reCAPTCHA expires
const onExpire = () => {
  recaptchaToken.value = "";
};

// validate inputs
function validate() {
  errors.email = "";
  errors.password = "";
  errors.password2 = "";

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

  if (password.value !== password2.value) {
      errors.password2 = "Passwords do not match.";
    }

  if (!recaptchaToken.value) {
      errors.recaptcha = "Please complete the reCAPTCHA.";
    }

  return !errors.email && !errors.password && !errors.password2 && !errors.recaptcha;
}

// Submit handler
const handleSubmit = async () => {
  if (!validate()) return;
  registersuccess.value = false
  try {
    error.value = "";
    success.value = "";

    const result = await auth.register({
      email: email.value,
      password: password.value,
      password2: password2.value,
      first_name: firstName.value,
      last_name: lastName.value,
      recaptcha: recaptchaToken.value,
    });

    success.value = result.message || "Registration successful! You can now log in.";
    registersuccess.value = true
  } catch (err: any) {
    error.value = err.response?.data?.recaptcha
    || err.response?.data?.email
    || err.response?.data?.password
    || err.response?.data?.error 
    || "Registration failed";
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
