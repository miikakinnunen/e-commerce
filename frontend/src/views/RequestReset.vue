<template>
  <div class="reset-container m-20">
    <h2 class="flex justify-center text-2xl font-bold mb-4">Reset Password</h2>

    <div class="flex justify-center">
      <form class="grid grid-cols-1 gap-4" @submit.prevent="handleRequest">
      <input class="border border-gray-300 rounded w-full p-2 focus:ring-2 focus:ring-blue-500 focus:outline-none" v-model="email" type="email" placeholder="Your email" required />
      <span class="flex justify-center">
        <button class=" bg-blue-600 text-white py-2 rounded hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors w-3/5" type="submit">Send reset link</button>
      </span>
    </form>
    </div>
    <p v-if="message">{{ message }}</p>
  </div>
</template>

<script setup lang="ts">
import { ref } from "vue";
import { useAuthStore } from "../stores/auth";

const auth = useAuthStore()
const email = ref("");
const message = ref("");

async function handleRequest() {
  const res = await auth.requestPasswordReset(email.value);
  message.value = res.detail;
}
</script>
