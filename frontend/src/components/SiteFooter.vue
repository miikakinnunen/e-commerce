<template>
  <footer class="mt-12 border-t pt-6 text-sm text-gray-600">
    <nav class="flex justify-center gap-6">
      <RouterLink
        to="/about"
        class="hover:text-gray-900"
      >
        About
      </RouterLink>

      <RouterLink
        to="/contact"
        class="hover:text-gray-900"
      >
        Contact
      </RouterLink>
    </nav>

    <p class="mt-4 mb-4 text-center text-xs text-gray-400">
      © {{ new Date().getFullYear() }} Niinuli's Book Shop
    </p>
  </footer>
</template>

<script setup lang="ts">
import { RouterLink } from 'vue-router'
</script>
