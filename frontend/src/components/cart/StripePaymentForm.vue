<template>
  <div class="border rounded-lg p-4 bg-white">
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
import { loadStripe, type Stripe, type StripeElements } from "@stripe/stripe-js";

const props = defineProps<{
  clientSecret: string;
  orderId: number;
}>();

const emit = defineEmits(["paymentSuccess", "paymentError"]);

const stripeRef = ref<Stripe | null>(null);
let elements: StripeElements | null = null; 

const stripePromise = loadStripe(import.meta.env.VITE_STRIPE_PUBLIC_KEY);

const loading = ref(false);
const error = ref("");

onMounted(async () => {
  const stripe = await stripePromise;
  
  if (stripe) {
    stripeRef.value = stripe;
    
    elements = stripe.elements({ clientSecret: props.clientSecret });
    const paymentElement = elements.create("payment");
    paymentElement.mount("#payment-element");
  } else {
    error.value = "Failed to load Stripe library. Check API key.";
    loading.value = false;
  }
});

async function confirmPayment() {
  loading.value = true;
  error.value = "";

  if (!stripeRef.value || !elements) {
    error.value = "Stripe elements not initialized.";
    loading.value = false;
    return;
  }

  const { error: stripeError } = await stripeRef.value.confirmPayment({
    elements,
    confirmParams: {
      return_url: window.location.origin + "/order-confirmation", 
    },
    redirect: "if_required",
  });

  loading.value = false;

  if (stripeError) {
    error.value = stripeError.message || "Payment failed.";
    emit("paymentError", error.value);
  } else {
    emit("paymentSuccess"); 
  }
}
</script>