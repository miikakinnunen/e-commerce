<template>
  <section
    class="max-w-2xl mx-auto bg-white shadow-md rounded-xl p-6 border-gray-300 border"
    aria-labelledby="order-confirmation-title"
  >
    <!-- Section heading (NOT h1) -->
    <h2
      id="order-confirmation-title"
      class="text-2xl font-bold text-green-700 mb-3"
    >
      Order pending payment
    </h2>

    <p class="text-gray-700 mb-4">
      Thank you for your order,
      <strong>{{ order.first_name }}</strong>.
      A confirmation has been sent to
      <strong>{{ order.email }}</strong>.
    </p>

    <p class="text-gray-700 mb-6 font-medium">
      This order is awaiting payment.
      Orders that do not receive a successful payment within
      <strong>15 minutes</strong> are automatically cancelled.
      If this order was created by mistake, you may cancel it and place a new one.
    </p>

    <!-- Order summary -->
    <div class="border-t pt-4 mt-4 space-y-3">
      <h3 class="text-lg font-semibold">Order summary</h3>

      <div
        v-for="item in order.items"
        :key="item.id"
        class="flex justify-between text-sm"
      >
        <span>{{ item.book_title }} × {{ item.quantity }}</span>
        <span>€{{ item.subtotal }}</span>
      </div>

      <div class="flex justify-between font-semibold pt-2 border-t">
        <span>Total</span>
        <span>€{{ order.total }}</span>
      </div>
    </div>

    <!-- Shipping details -->
    <div class="border-t pt-4 mt-4 space-y-1">
      <h3 class="text-lg font-semibold">Shipping details</h3>

      <p>{{ order.shipping_address.address_line1 }}</p>
      <p v-if="order.shipping_address.address_line2">
        {{ order.shipping_address.address_line2 }}
      </p>
      <p>
        {{ order.shipping_address.postal_code }}
        {{ order.shipping_address.city }}
      </p>
      <p>{{ order.shipping_address.country }}</p>
    </div>

    <!-- Shipping method -->
    <div v-if="order.shipping_option" class="border-t pt-4 mt-4">
      <h3 class="text-lg font-semibold">Shipping method</h3>
      <p>
        {{ order.shipping_option.name }}
        — €{{ order.shipping_option.price }}
      </p>
      <p class="text-sm text-gray-600">
        {{ order.shipping_option.description }}
      </p>
    </div>

    <!-- Actions -->
    <div class="mt-8 text-center">
      <button
        @click="cancelOrder(order.id)"
        class="bg-red-500 text-white px-4 py-2 rounded hover:bg-red-600 transition"
      >
        Cancel order
      </button>
    </div>

    <!-- Messages -->
    <p
      v-if="message"
      class="text-center text-green-600 font-medium mt-4"
      role="status"
    >
      {{ message }}
    </p>

    <p
      v-if="error"
      class="text-center text-red-600 font-medium mt-4"
      role="alert"
    >
      {{ error }}
    </p>
  </section>
</template>

<script setup lang="ts">
import { ref } from "vue";
import { useOrderStore } from "../../stores/order";

const orderStore = useOrderStore();
const order = orderStore.order;

const message = ref("");
const error = ref("");

async function cancelOrder(id: number) {
  message.value = "";
  error.value = "";

  try {
    await orderStore.cancelOrder(id);

    message.value = "Order cancelled successfully.";
    orderStore.displayMessage("Order cancelled successfully.");

    orderStore.order = null;

    window.location.reload();
  } catch (err) {
    console.error(err);
    error.value = "Failed to cancel the order.";
  }
}
</script>
