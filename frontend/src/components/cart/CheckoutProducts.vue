<template>
  <section
    class="container mx-auto py-8 max-w-4xl"
    aria-labelledby="checkout-products-title"
  >
    <h2 id="checkout-products-title" class="sr-only">
      Checkout producs
    </h2>

    <!-- Empty cart -->
    <div
      v-if="!cart.items?.length"
      class="text-gray-500 text-center py-12"
      role="status"
      aria-live="polite"
    >
      <p class="mb-2">Your cart is empty.</p>
      <RouterLink
        to="/"
        class="text-blue-600 hover:underline font-medium"
      >
        Continue shopping
      </RouterLink>
    </div>

    <!-- Cart table -->
    <div v-else>
      <div class="overflow-x-auto bg-white border border-gray-200">
        <table
          class="w-full border border-gray-200 rounded-lg overflow-hidden"
          aria-describedby="cart-summary"
        >
          <thead class="bg-white text-left text-sm text-gray-600 border border-gray-200">
            <tr>
              <th scope="col" class="p-3">Product</th>
              <th scope="col" class="p-3">Price</th>
              <th scope="col" class="p-3 w-20">Qty</th>
              <th scope="col" class="p-3">Subtotal</th>
              <th scope="col" class="p-3">
                <span class="sr-only">Actions</span>
              </th>
            </tr>
          </thead>

          <tbody class="divide-y">
            <CartItemRow
              v-for="item in cart.items"
              :key="item.id"
              :item="item"
              @update="updateItem"
              @remove="removeItem"
            />
          </tbody>
        </table>
      </div>

      <!-- Summary -->
      <CheckoutSummary
        id="cart-summary"
        :itemprices="cart.total"
        class="mt-6"
      />
    </div>
  </section>
</template>

<script setup lang="ts">
import { onMounted } from "vue";
import { storeToRefs } from "pinia";
import { useCartStore } from "../../stores/cart";

import CartItemRow from "./CartItemRow.vue";
import CheckoutSummary from "./CheckoutSummary.vue";

const store = useCartStore();
const { cart } = storeToRefs(store);

onMounted(async () => {
  if (!cart.value?.items?.length) {
    await store.loadCart();
  }
});

async function updateItem(itemId: number, qty: number) {
  await store.updateItem(itemId, qty);
}

async function removeItem(itemId: number) {
  await store.removeItem(itemId);
}
</script>
