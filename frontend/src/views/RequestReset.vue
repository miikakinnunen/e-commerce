<template>
  <main class="flex justify-center items-start min-h-screen p-6 bg-gray-50">
    <!-- Card container -->
    <div class="w-full max-w-md bg-white shadow-lg rounded-xl p-8">

      <!-- SEO H1 -->
      <h1 class="text-3xl font-bold text-center mb-6 text-gray-800">
        Reset Your Password
      </h1>

      <form
        class="grid grid-cols-1 gap-4"
        @submit.prevent="handleRequest"
        novalidate
        aria-labelledby="reset-heading"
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
            aria-describedby="email-feedback"
          />
        </section>

        <!-- Submit -->
        <div class="flex justify-center">
          <button
            type="submit"
            class="w-3/5 bg-gray-700 text-white py-2 rounded hover:bg-gray-900 focus:ring-2 focus:ring-gray-500 transition"
          >
            Send Reset Link
          </button>
        </div>

        <!-- Feedback -->
        <p
          v-if="message"
          id="email-feedback"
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

const email = ref("");
const message = ref("");

function handleRequest() {
  message.value = `If an account with ${email.value} exists, a reset link will be sent.`;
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
