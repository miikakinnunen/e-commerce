<template>
  <div class="container mx-auto p-8">
    <div v-if="!order" class="text-center text-gray-600">
      <p>No recent order, check your email for past orders.</p>
      <router-link to="/" class="text-blue-600 hover:underline">Go back home</router-link>
    </div>

    <div v-else class="max-w-2xl mx-auto bg-white shadow-md rounded-xl p-6">
      <h1 class="text-2xl font-bold text-green-700 mb-2">Order Confirmation</h1>
      <p class="text-gray-700 mb-6">
        Thank you for your order, <strong>{{ order.first_name }}</strong>!  
        A confirmation email has been sent to <strong>{{ order.email }}</strong>.
      </p>

      <div class="border-t pt-4 space-y-4 m-3">
        <h2 class="text-lg font-semibold">Order Summary</h2>
        <div v-for="item in order.items" :key="item.id" class="flex justify-between">
          <span>{{ item.book_title }} x{{ item.quantity }}</span>
          <span>€{{ item.subtotal }}</span>
        </div>
        
      </div>

      <div class="border-t pt-4 space-y-1 m-3">
        <h2 class="text-lg font-semibold">Shipping Details</h2>
        <p>{{ order.shipping_address.address_line1 }}</p>
        <p v-if="order.shipping_address.address_line2">{{ order.shipping_address.address_line2 }}</p>
        <p>{{ order.shipping_address.postal_code }} {{ order.shipping_address.city }}</p>
        <p>{{ order.shipping_address.country }}</p>
      </div>

      <div v-if="order.shipping_option" class="border-t pt-4 m-3">
        <h2 class="text-lg font-semibold">Shipping Method</h2>
        <p>{{ order.shipping_option.name }} — €{{ order.shipping_option.price }}</p>
        <p>{{ order.shipping_option.description }}</p>
      </div>

      <p class="text-right font-semibold mt-4">Total: €{{ order.total }}</p>

      <div v-if="orderStore.message" 
        class="flex justify-center rounded p-3 text-center bg-green-100 text-md font-bold mt-4 text-green-500">
        {{ orderStore.message }}
      </div>

      <div class="text-center mt-8">
        <router-link @click="clearOrder" to="/" class="bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700">
          Continue Shopping
        </router-link>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { useOrderStore } from "../stores/order";
const orderStore = useOrderStore();
const order = orderStore.order;

function clearOrder() {
  orderStore.clearOrder();
}
</script>
