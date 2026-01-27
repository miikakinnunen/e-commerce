<template>
  <main class="cart-page container mx-auto py-8 max-w-4xl">
    <h1 class="text-2xl font-semibold mb-6">
      Your Cart
    </h1>

    <!-- Back -->
    <button
      @click="goBack"
      class="mb-6 px-3 py-1.5 rounded-lg bg-white border border-gray-300 text-sm hover:bg-gray-200 transition"
      aria-label="Return to shop"
    >
      ← Continue shopping
    </button>

    <!-- Empty cart -->
    <div
      v-if="!cart.items?.length"
      class="text-gray-500 text-center py-12"
    >
      <p class="mb-2">Your cart is empty.</p>
      <RouterLink to="/" class="text-blue-600 hover:underline">
        Browse books
      </RouterLink>
    </div>

    <!-- Cart table -->
    <div v-else>
      <table class="w-full border border-gray-300 rounded-xl overflow-hidden bg-white">
        <caption class="sr-only">
          Shopping cart items
        </caption>

        <thead class="text-left text-gray-700 border border-gray-300 rounded-xl">
          <tr>
            <th scope="col" class="p-3">Product</th>
            <th scope="col" class="p-3">Price</th>
            <th scope="col" class="p-3 w-20">Quantity</th>
            <th scope="col" class="p-3">Subtotal</th>
            <th scope="col" class="p-3">
              <span class="sr-only">Actions</span>
            </th>
          </tr>
        </thead>

        <tbody>
          <CartItemRow
            v-for="item in cart.items"
            :key="item.id"
            :item="item"
            @update="updateItem"
            @remove="removeItem"
          />
        </tbody>
      </table>

      <!-- Error -->
      <p
        v-if="store.error"
        role="alert"
        class="mt-4 p-3 rounded bg-red-100 text-red-600 font-medium text-center"
      >
        {{ store.error }}
      </p>

      <!-- Summary -->
      <CartSummary :total="cart.total" class="mt-6" />
    </div>

    <!-- Suggestions -->
    <section
      v-if="cart.items?.length"
      class="mt-10"
      aria-labelledby="cart-suggestions-heading"
    >
      <!-- <h2
        id="cart-suggestions-heading"
        class="text-lg font-semibold mb-4"
      >
        You may also like
      </h2> -->

      <CartSuggestionComponent />
    </section>
  </main>
</template>


<script setup lang="ts">
import { onMounted, computed } from "vue";
import { storeToRefs } from "pinia";
import { useCartStore } from "../stores/cart";
import CartItemRow from "../components/cart/CartItemRow.vue";
import CartSummary from "../components/cart/CartSummary.vue";
import router from "../router";
import CartSuggestionComponent from "../components/cart/CartSuggestionComponent.vue";

const store = useCartStore();
const { cart } = storeToRefs(store);

function goBack() {
  router.push("/")
}


onMounted(async () => {
  store.error = null;
  await store.loadCart(); // Ensure cart is loaded

});

async function updateItem(itemId: number, qty: number) {
  await store.updateItem(itemId, qty);
}

async function removeItem(itemId: number) {
  await store.removeItem(itemId);
}
</script>
