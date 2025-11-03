<template>
  <div class="border rounded-lg p-4 bg-gray-50">
    <h2 class="text-lg font-semibold mb-2">Payment</h2>
    <form @submit.prevent="confirmPayment">
      <!-- The payment element container -->
      <div id="payment-element" class="mb-4"></div>

      <button
        type="submit"
        class="w-full bg-green-600 text-white py-2 rounded hover:bg-green-700 transition"
        :disabled="loading || !stripeRef"
      >
        {{ loading ? "Processing..." : "Pay Now" }}
      </button>
    </form>
    <div v-if="error" class="text-red-600 mt-2 text-sm">{{ error }}</div>
    <div v-if="loading" class="text-center text-gray-500 mt-2">Loading payment elements...</div>
    <div v-if="!stripeRef && !loading" class="text-red-600 mt-2">
      Error loading Stripe. Check your public key.
    </div>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from "vue";
// Import necessary types for better type safety
import { loadStripe, type Stripe, type StripeElements } from "@stripe/stripe-js";

const props = defineProps<{
  clientSecret: string;
  orderId: number;
}>();

const emit = defineEmits(["paymentSuccess", "paymentError"]);

// 1. Declare a reactive reference to hold the resolved Stripe object
const stripeRef = ref<Stripe | null>(null);
let elements: StripeElements | null = null; // Also store elements safely

// NOTE: We assume VITE_STRIPE_PUBLIC_KEY is correctly defined in your environment
const stripePromise = loadStripe(import.meta.env.VITE_STRIPE_PUBLIC_KEY);

const loading = ref(false);
const error = ref("");

onMounted(async () => {
  const stripe = await stripePromise;
  
  // 2. Assign the resolved Stripe object to the reactive reference
  if (stripe) {
    stripeRef.value = stripe;
    
    // Initialize elements using the resolved stripe object
    elements = stripe.elements({ clientSecret: props.clientSecret });
    const paymentElement = elements.create("payment");
    paymentElement.mount("#payment-element");
  } else {
    // Handle case where loadStripe failed (e.g., bad public key)
    error.value = "Failed to load Stripe library. Check API key.";
    loading.value = false;
  }
});

async function confirmPayment() {
  loading.value = true;
  error.value = "";

  // 3. Use the stored reactive reference and perform a null check
  if (!stripeRef.value || !elements) {
    error.value = "Stripe elements not initialized.";
    loading.value = false;
    return;
  }

  // Use the safely accessed stripe object (stripeRef.value)
  const { error: stripeError } = await stripeRef.value.confirmPayment({
    elements,
    confirmParams: {
      // NOTE: This URL is where the user returns AFTER a bank redirect (like iDEAL).
      // Stripe then sends the *final* result to your webhook in the background.
      return_url: window.location.origin + "/order-confirmation", 
    },
    redirect: "if_required",
  });

  loading.value = false;

  if (stripeError) {
    error.value = stripeError.message || "Payment failed.";
    emit("paymentError", error.value);
  } else {
    // If stripeError is null, the payment was either successful immediately 
    // or requires no further action (the user returns to /order-confirmation).
    emit("paymentSuccess"); 
  }
}
</script>