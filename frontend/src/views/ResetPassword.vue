<template>
  <main class="flex justify-center items-start min-h-screen p-6 bg-gray-50">
    <div class="w-full max-w-md bg-white shadow-lg rounded-xl p-8">

      <!-- SEO H1 -->
      <h1 class="text-3xl font-bold text-center mb-6">
        Set a New Password
      </h1>

      <form
        class="grid grid-cols-1 gap-4"
        @submit.prevent="handleReset"
        novalidate
        aria-labelledby="reset-heading"
      >
        <!-- New Password -->
        <section>
          <label for="password" class="block font-medium text-gray-700">
            New Password *
          </label>
          <input
            id="password"
            v-model="password"
            type="password"
            placeholder="Enter new password"
            required
            class="border border-gray-300 rounded w-full p-2 focus:ring-2 focus:ring-blue-500 focus:outline-none"
            aria-describedby="password-feedback"
          />
        </section>

        <!-- Confirm Password -->
        <section>
          <label for="confirm-password" class="block font-medium text-gray-700">
            Confirm New Password *
          </label>
          <input
            id="confirm-password"
            v-model="confirmPassword"
            type="password"
            placeholder="Confirm new password"
            required
            class="border border-gray-300 rounded w-full p-2 focus:ring-2 focus:ring-blue-500 focus:outline-none"
            aria-describedby="password-feedback"
          />
        </section>

        <!-- Submit -->
        <div class="flex justify-center">
          <button
            type="submit"
            class="w-2/3 bg-blue-600 text-white py-2 rounded hover:bg-blue-700 focus:ring-2 focus:ring-blue-500 transition"
          >
            Reset Password
          </button>
        </div>

        <!-- Feedback -->
        <p
          v-if="message"
          id="password-feedback"
          class="mt-2 text-center text-green-600"
          role="alert"
          aria-live="polite"
        >
          {{ message }}
        </p>
      </form>
    </div>
  </main>
</template>

<script setup lang="ts">
import { ref } from "vue";
import { useRoute } from "vue-router";
import { useAuthStore } from "../stores/auth";

const auth = useAuthStore();
const route = useRoute();

// URL params
const uid = route.query.uid as string;
const token = route.query.token as string;

const password = ref("");
const confirmPassword = ref("");
const message = ref("");

async function handleReset() {
  try {
    const res = await auth.confirmPasswordReset(uid, token, password.value, confirmPassword.value);
    message.value = res.message || "Password reset successfully!";
  } catch (err: any) {
    console.error("Reset error", err);
    message.value = err.response?.data?.detail || "Reset failed.";
  }
}
</script>

<style scoped>

input, button {
  font-size: 1rem; 
}

h1 {
  font-size: 1.875rem; 
}

button {
  cursor: pointer;
}

.text-green-600 {
  color: #16a34a; 
}
</style>
