<template>
  <main class="max-w-4xl mx-auto p-6 space-y-8">

    <h1 class="text-4xl font-bold text-center">
      About Us
    </h1>
    
    <button
      @click="goBack"
      class="mb-4 px-3 py-1.5 rounded-lg bg-gray-100 border border-gray-300
             text-sm hover:bg-gray-200 transition
             focus-visible:ring-2 focus-visible:ring-blue-500"
    >
      ← To Main Page
    </button>

    <section>
      <h2 class="text-2xl font-semibold mb-2">
        Our Mission
      </h2>
      <p class="text-gray-700">
        We aim to spread the good word of Overlord Thzek'Adur through hidden
        subconscious messages spread across our wide collection of books!
      </p>
    </section>

    <section>
      <h2 class="text-2xl font-semibold mb-2">
        Who We Are
      </h2>
      <p class="text-gray-700">
        We are professional space aliens who are most definitely NOT here
        to take over the world!
      </p>
    </section>

    <section>
      <h2 class="text-2xl font-semibold mb-2">
        Connect With Us
      </h2>
      <nav aria-label="Social links" class="flex gap-4">
        <a href="#" class="social focus-visible:ring-2 focus-visible:ring-blue-500">
          Twitter
        </a>
        <a href="#" class="social focus-visible:ring-2 focus-visible:ring-blue-500">
          GitHub
        </a>
        <a href="#" class="social focus-visible:ring-2 focus-visible:ring-blue-500">
          LinkedIn
        </a>
      </nav>
    </section>

  </main>
</template>


<script setup lang="ts">

import { useHead } from '@vueuse/head'
import router from "../router";

function goBack() {
  router.push("/");
}
useHead(() => {
  return {
    title: `About Us | Niinuli's Book Shop`,
    meta: [
      {
        name: 'description',
        content: `Learn about us! Who we are and why do we do what we do! `
      },
      {
      rel: 'canonical',
      href: 'https://localhost:5173/about'
    }
    ]
  }
})
</script>
<style scoped>
.social {
  @apply text-blue-600 hover:underline;
}
</style>
