<template>
  <div>
    <h2>Set a new password</h2>
    <form @submit.prevent="handleReset">
      <input v-model="password" type="password" placeholder="New password" required />
      <input v-model="confirmPassword" type="password" placeholder="Confirm new password" required />
      <button type="submit">Reset</button>
    </form>
    <p v-if="message">{{ message }}</p>
  </div>
</template>

<script setup lang="ts">
import { ref } from "vue";
import { useRoute } from "vue-router";
import { useAuthStore } from "../stores/auth";

const auth = useAuthStore();
const route = useRoute();
const uid = route.query.uid as string;
const token = route.query.token as string;

const password = ref("");
const confirmPassword = ref("");
const message = ref("");

async function handleReset() {
  try {
    const res = await auth.confirmPasswordReset(uid, token, password.value, confirmPassword.value,);
    message.value = res.message;
  } catch (err: any) {
    console.log("ERROR", err)
    message.value = err.response?.data?.detail || "Reset failed.";
  }
}
</script>
