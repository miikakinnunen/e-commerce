<template>
  <main class="flex justify-center items-start min-h-screen p-6 bg-gray-50">
    <!-- Card container -->
    <div class="w-full max-w-md bg-white shadow-lg rounded-xl p-8">

      <!-- SEO H1 -->
      <h1 class="text-3xl font-bold text-center mb-6 text-gray-800">
        Register for <p>Niinuli's Book Shop</p>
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

      <div v-if="!auth.user">
        <form
          class="grid grid-cols-1 gap-4"
          @submit.prevent="handleSubmit"
          novalidate
          aria-labelledby="register-heading"
        >
          <!-- Email -->
          <section>
            <label for="email" class="block font-medium text-gray-700">
              Email Address *
            </label>
            <input
              id="email"
              v-model="email"
              type="email"
              placeholder="you@example.com"
              required
              class="border border-gray-300 rounded w-full p-2 focus:ring-2 focus:ring-blue-500 focus:outline-none"
              aria-describedby="email-error"
            />
            <p v-if="errors.email" id="email-error" class="text-red-600 text-sm mt-1">
              {{ errors.email }}
            </p>
          </section>

          <!-- Password -->
          <section>
            <label for="password" class="block font-medium text-gray-700">
              Password *
            </label>
            <input
              id="password"
              v-model="password"
              type="password"
              placeholder="Enter password"
              required
              class="border border-gray-300 rounded w-full p-2 focus:ring-2 focus:ring-blue-500 focus:outline-none"
              aria-describedby="password-error"
            />
            <p v-if="errors.password" id="password-error" class="text-red-600 text-sm mt-1">
              {{ errors.password }}
            </p>
          </section>

          <!-- Confirm Password -->
          <section>
            <label for="password2" class="block font-medium text-gray-700">
              Confirm Password *
            </label>
            <input
              id="password2"
              v-model="password2"
              type="password"
              placeholder="Confirm password"
              required
              class="border border-gray-300 rounded w-full p-2 focus:ring-2 focus:ring-blue-500 focus:outline-none"
              aria-describedby="password2-error"
            />
            <p v-if="errors.password2" id="password2-error" class="text-red-600 text-sm mt-1">
              {{ errors.password2 }}
            </p>
          </section>

          <!-- Optional Names -->
          <section>
            <label for="firstName" class="block font-medium text-gray-700">First Name</label>
            <input
              id="firstName"
              v-model="firstName"
              placeholder="First Name"
              class="border border-gray-300 rounded w-full p-2 focus:ring-2 focus:ring-blue-500 focus:outline-none"
            />
          </section>

          <section>
            <label for="lastName" class="block font-medium text-gray-700">Last Name</label>
            <input
              id="lastName"
              v-model="lastName"
              placeholder="Last Name"
              class="border border-gray-300 rounded w-full p-2 focus:ring-2 focus:ring-blue-500 focus:outline-none"
            />
          </section>

          <!-- reCAPTCHA -->
          <section class="flex justify-center my-4">
            <RecaptchaV2
              @widget-id="handleWidgetId"
              @load-callback="onVerify"
              @expired-callback="onExpire"
            />
          </section>
          <p v-if="errors.recaptcha" class="text-red-600 text-sm text-center">
            {{ errors.recaptcha }}
          </p>

          <!-- Submit -->
          <button
            type="submit"
            class="w-full bg-blue-600 text-white py-2 rounded hover:bg-blue-700 focus:ring-2 focus:ring-blue-500 transition"
          >
            Sign Up
          </button>

          <!-- Divider -->
          <div class="flex justify-center items-center text-sm font-semibold my-2 text-gray-500">
            <span class="mx-2">OR</span>
          </div>

          <!-- Google Login -->
          <section class="flex justify-center" aria-label="Sign up with Google">
            <GoogleLogin :callback="handleGoogleLogin" />
          </section>
        </form>

        <!-- Global feedback -->
        <p v-if="error" class="text-red-600 mt-4 text-center font-semibold">{{ error }}</p>
        <p v-if="success" class="text-green-600 mt-4 text-center font-semibold">{{ success }}</p>
        <div v-if="registersuccess" class="mt-4 text-center">
          <router-link to="/login" class="text-blue-600 underline">Log in</router-link>
        </div>
      </div>

      <!-- Already registered -->
      <div v-else class="text-center mt-4">
        <h2 class="text-xl font-semibold">You are already registered</h2>
      </div>
    </div>
  </main>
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

function goBack() {
  router.push("/")
}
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
/* Accessibility / contrast improvements */
.error {
  color: #dc2626;
}
.success {
  color: #16a34a;
}

/* Ensure font sizes are relative (rem) */
h1 { font-size: 1.875rem; } /* 30px */
h2 { font-size: 1.25rem; }   /* 20px */
input, button { font-size: 1rem; } /* 16px */
</style>