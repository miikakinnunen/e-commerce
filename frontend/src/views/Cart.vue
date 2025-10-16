<!-- src/views/Cart.vue -->
<template>
  <div class="cart-page container mx-auto py-8">
    <h1 class="text-2xl font-semibold mb-6">Your Cart</h1>

    <!-- Empty cart -->
    <div v-if="!cart.items?.length" class="text-gray-500 text-center py-12">
      <p>Your cart is empty.</p>
      <RouterLink to="/" class="text-blue-500 hover:underline">Continue shopping</RouterLink>
    </div>

    <!-- Cart table -->
    <div v-else>
      <table class="w-full border-collapse">
        <thead class="border-b text-left text-gray-600">
          <tr>
            <th class="p-3">Product</th>
            <th class="p-3">Price</th>
            <th class="p-3 w-24">Qty</th>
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

      <CartSummary :total="cart.total" class="mt-6" />
    </div>
  </div>
</template>

<script setup lang="ts">
import { onMounted } from "vue";
import { storeToRefs } from "pinia";
import { useCartStore } from "../stores/cart";
import CartItemRow from "../components/CartItemRow.vue";
import CartSummary from "../components/CartSummary.vue";

const store = useCartStore();
const { cart, loading, error } = storeToRefs(store);

onMounted(async () => {
  await store.loadCart(); // Ensure cart is loaded
});

async function updateItem(itemId: number, qty: number) {
  await store.updateItem(itemId, qty);
}

async function removeItem(itemId: number) {
  await store.removeItem(itemId);
}
</script>


<style scoped>
.container {
  max-width: 900px;
}
table {
  width: 100%;
  border-collapse: collapse;
}
th, td {
  border-bottom: 1px solid #e5e7eb;
}
</style>
