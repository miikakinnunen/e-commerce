<!-- src/components/CartSummary.vue -->
<template>
  <aside
    class="flex justify-end text-gray-800"
    aria-labelledby="cart-summary-heading"
  >
    <div class="border rounded p-4 w-64 bg-white border-gray-300">
      <h2
        id="cart-summary-heading"
        class="text-lg font-semibold mb-3"
      >
        Order summary
      </h2>

      <p class="flex justify-between text-base font-medium mb-4">
        <span>Total:</span>
        <span>{{ formatPrice(total) }}</span>
      </p>

      <button
        class="w-full bg-blue-600 text-white py-2 rounded hover:bg-blue-700 disabled:opacity-50"
        @click="goToCheckout"
        :disabled="!!cartStore.error"
        aria-disabled="cartStore.error ? 'true' : 'false'"
      >
        Proceed to checkout
      </button>
    </div>
  </aside>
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
