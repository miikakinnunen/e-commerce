<template>
  <div class="cart-page container mx-auto py-8 max-w-4xl">
    <h1 class="text-2xl font-semibold mb-6">Your Cart</h1>

    <!-- Empty cart -->
     <button
      @click="goBack"
      class="mb-4 px-3 py-1.5 rounded-lg bg-gray-100 border border-gray-300 text-sm hover:bg-gray-200 transition"
    >
      ← Back
    </button>

    <div v-if="!cart.items?.length" class="text-gray-500 text-center py-12">
      <p>Your cart is empty.</p>
      <RouterLink to="/" class="text-blue-500 hover:underline">
        Continue shopping
      </RouterLink>
    </div>

    <!-- Cart table -->
    <div v-else>
      <table class="w-full border border-gray-200 rounded overflow-hidden">
        <thead class="bg-gray-200 text-left text-gray-600">
          <tr>
            <th class="p-3">Product</th>
            <th class="p-3">Price</th>
            <th class="p-3 w-20">Qty</th>
            <th class="p-3">Subtotal</th>
            <th class="p-3"></th>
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

      <div v-if="store.error" class="flex justify-center rounded p-3 text-center bg-red-100 text-md font-bold mt-4 text-red-500">{{ store.error }}</div>

      <CartSummary :total="cart.total" class="mt-6" />

      
    </div>
    
    <div v-if="cart.items?.length">
      <!--CartSuggestions-->
      <CartSuggestionComponent />
    </div>
    
  </div>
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
