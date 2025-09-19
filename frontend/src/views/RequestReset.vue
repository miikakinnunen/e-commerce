<template>
  <div>
    <h2>Reset Password</h2>
    <form @submit.prevent="handleRequest">
      <input v-model="email" type="email" placeholder="Your email" required />
      <button type="submit">Send reset link</button>
    </form>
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
