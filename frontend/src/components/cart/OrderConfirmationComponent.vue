<template>
  <div class="container mx-auto p-8">
    <div v-if="!order" class="text-center text-gray-600">
      <p>No recent order found.</p>
      <router-link to="/" class="text-blue-600 hover:underline">Go back home</router-link>
    </div>

    <div v-else class="max-w-2xl mx-auto bg-white shadow-md rounded-xl p-6">
      <h1 class="text-2xl font-bold text-green-700 mb-2">Order Pending Payment</h1>
      <p class="text-gray-700 mb-6">
        Thank you for your order, <strong>{{ order.first_name }}</strong>  
        We have received your order, and confirmation has been sent to <strong>{{ order.email }}</strong>.
      </p>

      <p class="text-gray-700 mb-6">
        <strong>Order is still pending payment, orders that do not receive successful payment within 15 minutes are automatically canceled.
            If the order is unintentional or filled with wrong details you can also cancel the current order and create a new one.
        </strong>  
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
      <div class="text-center mt-8">
        <button @click="cancelOrder(order.id)" class="bg-red-500 text-white px-4 py-2 rounded hover:bg-red-700">
          Cancel Order
        </button>
      </div>
      
      <div v-if="orderStore.message" class="flex justify-center text-md font-bold mt-4 text-green-500">{{ orderStore.message }}</div>
      <div class="flex justify-center text-md font-bold mt-4">
        <span v-if="message" class="text-green-500">
            {{ message }}
        </span>
        <span v-if="error" class=" text-red-500">
            {{ error }}
        </span>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { useCartStore } from "../../stores/cart";
import { useOrderStore } from "../../stores/order";
import { ref } from "vue";

const orderStore = useOrderStore();
const cartStore = useCartStore();
const order = orderStore.order;
const message = ref("");
const error = ref("");

async function cancelOrder(id: number) {
    message.value = ""
    error.value = ""
    try {
        const resp = await orderStore.cancelOrder(id)
        message.value = "Order Canceled Successfully!"
        orderStore.displayMessage("Order Canceled Successfully!")
        //cartStore.clearCart();
        //orderStore.clearOrder();
        orderStore.order = null
        //window.location.reload();
    } catch (err: any) {
        orderStore.error = err
        error.value = "Failed to Cancel Order Manually"
        
    }
}
</script>
