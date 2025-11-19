<template>
  <div class="m-20">
    <h2 class="flex justify-center text-2xl font-bold mb-4" >Set a new password</h2>
    <div class="flex justify-center">
      <form class="grid grid-cols-1 gap-4" @submit.prevent="handleReset">
        <input class="border border-gray-300 rounded w-full p-2 focus:ring-2 focus:ring-blue-500 focus:outline-none" v-model="password" type="password" placeholder="New password" required />
        <input class="border border-gray-300 rounded w-full p-2 focus:ring-2 focus:ring-blue-500 focus:outline-none" v-model="confirmPassword" type="password" placeholder="Confirm new password" required />
        <div class="flex justify-center">
          <button class="w-2/3 bg-blue-600 text-white py-2 rounded hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors" type="submit">Reset</button>
        </div>
      </form>
    </div>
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
