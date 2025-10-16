<template>
  <router-link
    to="/cart"
    class="relative inline-flex items-center justify-center p-2 text-gray-700 hover:text-blue-600 transition"
  >
    <!-- 🛒 Icon -->
    <svg
      xmlns="http://www.w3.org/2000/svg"
      class="w-6 h-6"
      fill="none"
      viewBox="0 0 24 24"
      stroke="currentColor"
    >
      <path
        stroke-linecap="round"
        stroke-linejoin="round"
        stroke-width="2"
        d="M3 3h2l.4 2M7 13h10l4-8H5.4M7 13L5.4 5M7 13l-2 9m0 0h14m-14 0a2 2 0 104 0m10 0a2 2 0 104 0"
      />
    </svg>

    <!-- 🔢 Badge -->
    <span
      v-if="cartStore.itemCount > 0"
      class="absolute -top-1 -right-1 bg-red-600 text-white text-xs rounded-full px-1.5 py-0.5"
    >
      {{ cartStore.itemCount }}
    </span>
  </router-link>
</template>

<script setup lang="ts">
import { useCartStore } from "../../stores/cart";


const cartStore = useCartStore();
</script>
