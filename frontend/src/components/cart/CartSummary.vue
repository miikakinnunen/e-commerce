<!-- src/components/CartSummary.vue -->
<template>
  <div class="flex justify-end">
    <div class="border rounded p-4 w-64">
      <p class="flex justify-between text-lg font-medium mb-2">
        <span>Total:</span>
        <span>{{ formatPrice(total) }}</span>
      </p>
      <button
        class="w-full bg-blue-600 text-white py-2 rounded hover:bg-blue-700"
        @click="goToCheckout"
      >
        Checkout
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { useRouter } from 'vue-router'; // 1. Import useRouter
import { useCartStore } from "../../stores/cart";

const router = useRouter();
const props = defineProps<{ total: string }>();
const cartStore = useCartStore();


function formatPrice(value: string) {
  return `${parseFloat(value).toFixed(2)} €`;
}

function goToCheckout() {
  if (!cartStore.error) {
    router.push('/checkout');
  }
}
</script>
