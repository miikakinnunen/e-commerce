<template>
  <main class="flex justify-center items-start min-h-screen p-6 bg-gray-50">

    <div class="w-full max-w-2xl bg-white shadow-lg rounded-xl p-8 mt-20">
      
      <div class="flex justify-center mb-8">
        <button
          @click="goBack"
          class="px-3 py-1.5 rounded-lg bg-gray-100 border border-gray-300 text-sm hover:bg-gray-200 transition focus-visible:ring-2 focus-visible:ring-blue-500"
        >
          ← Main Page
        </button>
      </div>
      <h1 class="text-2xl font-bold mb-3 text-center text-gray-800">
        About Us
      </h1>
      

      <div class="space-y-6">
        <section>
          <h2 class="text-lg font-semibold mb-2 text-gray-800">Our Mission</h2>
          <p class="text-gray-600 text-sm leading-relaxed">
            We aim to spread the good word of Overlord Thzek'Adur through hidden
            subconscious messages spread across our wide collection of books!
          </p>
        </section>

        <section>
          <h2 class="text-lg font-semibold mb-2 text-gray-800">Who We Are</h2>
          <p class="text-gray-600 text-sm leading-relaxed">
            We are professional space aliens who are most definitely NOT here
            to take over the world!
          </p>
        </section>

        <section>
          <h2 class="text-lg font-semibold mb-2 text-gray-800">Connect With Us</h2>
          <nav aria-label="Social links" class="flex gap-4 text-blue-600 text-sm">
            <a href="#" class="hover:underline focus-visible:ring-2 focus-visible:ring-blue-500">Twitter</a>
            <a href="#" class="hover:underline focus-visible:ring-2 focus-visible:ring-blue-500">GitHub</a>
            <a href="#" class="hover:underline focus-visible:ring-2 focus-visible:ring-blue-500">LinkedIn</a>
          </nav>
        </section>
      </div>
    </div>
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
