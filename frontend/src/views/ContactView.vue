<template>
  <main class="flex justify-center items-start min-h-screen p-6 bg-gray-50">
    <div class="w-full max-w-md bg-white shadow-lg rounded-xl p-8">
      <div class="flex justify-center mb-4">
        <button
          @click="goBack"
          class="px-3 py-1.5 rounded-lg bg-gray-100 border border-gray-300 text-sm hover:bg-gray-200 transition focus-visible:ring-2 focus-visible:ring-blue-500"
        >
          ← Main Page
        </button>
      </div>

      <h1 class="text-2xl font-bold mb-8 text-center text-gray-800">
        Contact Support
      </h1>

      <form @submit.prevent="submit" class="grid grid-cols-1 gap-4" novalidate>
        <div>
          <label for="name" class="sr-only">Your name</label>
          <input
            id="name"
            v-model="form.name"
            type="text"
            placeholder="Your Name"
            class="border border-gray-300 rounded w-full p-2 focus:ring-2 focus:ring-blue-500 outline-none"
            required
          />
        </div>

        <div>
          <label for="email" class="sr-only">Your email</label>
          <input
            id="email"
            v-model="form.email"
            type="email"
            placeholder="Email Address"
            class="border border-gray-300 rounded w-full p-2 focus:ring-2 focus:ring-blue-500 outline-none"
            required
          />
        </div>

        <div>
          <label for="message" class="sr-only">Message</label>
          <textarea
            id="message"
            v-model="form.message"
            rows="4"
            placeholder="How can we help?"
            class="border border-gray-300 rounded w-full p-2 focus:ring-2 focus:ring-blue-500 outline-none"
            required
          ></textarea>
        </div>

        <button
          type="submit"
          class="bg-blue-600 text-white py-2 rounded hover:bg-blue-700 transition"
          :disabled="loading"
        >
          {{ loading ? "Sending…" : "Send Message" }}
        </button>

        <p v-if="success" role="status" class="text-green-600 text-center font-semibold text-sm">
          {{ success }}
        </p>
        <p v-if="error" role="alert" class="text-red-600 text-center font-semibold text-sm">
          {{ error }}
        </p>
      </form>
    </div>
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
