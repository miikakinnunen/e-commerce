<template>
  <main class="max-w-2xl mx-auto p-6">

    <h1 class="text-3xl font-bold mb-6 text-center">
      Contact Support
    </h1>

    <button
      @click="goBack"
      class="mb-4 px-3 py-1.5 rounded-lg bg-gray-100 border border-gray-300
             text-sm hover:bg-gray-200 transition
             focus-visible:ring-2 focus-visible:ring-blue-500"
    >
      ← To Main Page
    </button>

    <form @submit.prevent="submit" class="space-y-4" novalidate>

      <div>
        <label for="name" class="block text-sm font-medium">
          Your name
        </label>
        <input
          id="name"
          v-model="form.name"
          type="text"
          class="input"
          required
        />
      </div>

      <div>
        <label for="email" class="block text-sm font-medium">
          Your email
        </label>
        <input
          id="email"
          v-model="form.email"
          type="email"
          class="input"
          required
        />
      </div>

      <div>
        <label for="message" class="block text-sm font-medium">
          Message
        </label>
        <textarea
          id="message"
          v-model="form.message"
          rows="5"
          class="input"
          required
        />
      </div>

      <button
        class="btn-primary w-full focus-visible:ring-2 focus-visible:ring-blue-500"
        :disabled="loading"
      >
        {{ loading ? "Sending…" : "Send message" }}
      </button>

      <p v-if="success" role="status" class="text-green-600">
        {{ success }}
      </p>

      <p v-if="error" role="alert" class="text-red-600">
        {{ error }}
      </p>

    </form>
  </main>
</template>


<script setup lang="ts">
import { ref, reactive } from "vue";
import { adminContactService } from "../services/admin";
import { useHead } from '@vueuse/head'
import router from "../router";

function goBack() {
  router.push("/");
}


const form = reactive({
  name: "",
  email: "",
  message: "",
});

const loading = ref(false);
const success = ref("");
const error = ref("");

useHead(() => {
  return {
    title: `Contact Support | Niinuli's Book Shop`,
    meta: [
      {
        name: 'description',
        content: `Need help from our support team? Contact Niinuli's Book Shop for assistance with books, shipping or techincal issues`
      },
      {
      rel: 'canonical',
      href: 'https://localhost:5173/contact'
    }
    ]
  }
})

async function submit() {
  success.value = "";
  error.value = "";
  loading.value = true;

  try {
    const res = await adminContactService.submitContactForm(form)
    console.log("RES ", res)

    success.value = "Your message has been sent. We'll get back to you shortly.";
    form.name = "";
    form.email = "";
    form.message = "";
  } catch (err:any) {
    error.value = err.response?.data?.detail ||  "Failed to send message.";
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
.block {
  @apply font-semibold
}
</style>
