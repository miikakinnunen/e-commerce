<template>
  <div class="max-w-2xl mx-auto p-6">
    <h1 class="text-3xl font-bold mb-6 text-center">Contact Support</h1>

    <form @submit.prevent="submit" class="space-y-4">
      <input
        v-model="form.name"
        type="text"
        placeholder="Your name"
        class="input"
        required
      />

      <input
        v-model="form.email"
        type="email"
        placeholder="Your email"
        class="input"
        required
      />

      <textarea
        v-model="form.message"
        placeholder="Your message"
        rows="5"
        class="input"
        required
      />

      <button
        class="btn-primary w-full"
        :disabled="loading"
      >
        {{ loading ? "Sending..." : "Send message" }}
      </button>

      <p v-if="success" class="text-green-600">{{ success }}</p>
      <p v-if="error" class="text-red-600">{{ error }}</p>
    </form>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from "vue";

const form = reactive({
  name: "",
  email: "",
  message: "",
});

const loading = ref(false);
const success = ref("");
const error = ref("");

async function submit() {
  success.value = "";
  error.value = "";
  loading.value = true;

  try {
    // Placeholder: wire to backend later
    await new Promise(r => setTimeout(r, 800));

    success.value = "Your message has been sent. We'll get back to you shortly.";
    form.name = "";
    form.email = "";
    form.message = "";
  } catch {
    error.value = "Failed to send message.";
  } finally {
    loading.value = false;
  }
}
</script>

<style scoped>
.input {
  @apply w-full border rounded p-3 focus:ring-2 focus:ring-blue-500 outline-none;
}
.btn-primary {
  @apply bg-blue-600 text-white py-2 rounded hover:bg-blue-700 transition;
}
</style>
