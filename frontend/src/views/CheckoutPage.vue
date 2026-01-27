<template>
  <div class="container mx-auto p-6">
    <main role="main" aria-labelledby="checkout-title">

      <!-- Navigation -->
      <button
        @click="goBack"
        class="mb-4 px-3 py-1.5 rounded-lg bg-white border border-gray-300 text-sm hover:bg-gray-200 transition"
      >
        ← Back to cart
      </button>

      <!-- Heading -->
      <h1 id="checkout-title" class="text-2xl font-bold mb-6">
        Checkout
      </h1>

      <div class="grid md:grid-cols-2 gap-8">

        <!-- LEFT: FORM -->
        <form
          v-if="!order"
          @submit.prevent="submitOrder"
          class="space-y-5 border rounded-xl border-gray-300 p-3 bg-white"
          novalidate
        >
          <h2 class="text-xl font-semibold">
            Shipping information
          </h2>

          <!-- Name -->
          <div class="grid grid-cols-2 gap-4">
            <div>
              <label class="block text-sm font-medium mb-1">First name</label>
              <input
                v-model="form.first_name"
                required
                class="input"
              />
            </div>

            <div>
              <label class="block text-sm font-medium mb-1">Last name</label>
              <input
                v-model="form.last_name"
                required
                class="input"
              />
            </div>
          </div>

          <!-- Email -->
          <div>
            <label class="block text-sm font-medium mb-1">Email</label>
            <input
              v-model="form.email"
              type="email"
              required
              aria-invalid="!!errors.email"
              aria-describedby="email-error"
              class="input w-2/3"
            />
            <p
              v-if="errors.email"
              id="email-error"
              class="text-sm text-red-600 mt-1"
            >
              {{ errors.email }}
            </p>
          </div>

          <!-- Address autocomplete -->
          <div class="relative">
            <label class="block text-sm font-medium mb-1">
              Street address
            </label>

            <input
              v-model="form.shipping_address.address_line1"
              required
              aria-autocomplete="list"
              aria-expanded="showSuggestions"
              aria-controls="address-suggestions"
              @input="fetchSuggestions(form.shipping_address.address_line1)"
              @focus="showSuggestions = suggestions.length > 0"
              class="input w-2/3"
              placeholder="Building address e.g Maaherrantie 5"
            />

            <ul
              v-if="showSuggestions"
              id="address-suggestions"
              role="listbox"
              class="absolute z-10 bg-white border rounded shadow w-full max-h-48 overflow-auto mt-1"
            >
              <li
                v-for="(s, i) in suggestions"
                :key="i"
                role="option"
                tabindex="0"
                @click="selectSuggestion(s)"
                @keydown.enter.prevent="selectSuggestion(s)"
                class="p-2 hover:bg-gray-100 cursor-pointer text-sm"
              >
                {{ s.formatted }}
              </li>
            </ul>
          </div>

          <!-- Address line 2 -->
          <div>
            <label class="block text-sm font-medium mb-1">
              Apartment / unit
            </label>
            <input
              v-model="form.shipping_address.address_line2"
              class="input"
              placeholder="Appartment address e.g B 23"

            />
          </div>

          <!-- City / postal / country -->
          <div class="grid grid-cols-3 gap-4">
            <div>
              <label class="block text-sm font-medium mb-1">Postal code</label>
              <input v-model="form.shipping_address.postal_code" required class="input" />
            </div>
            <div>
              <label class="block text-sm font-medium mb-1">City</label>
              <input v-model="form.shipping_address.city" required class="input" />
            </div>
            
          </div>

          <div class="grid grid-cols-1">
            <div>
              <label class="block text-sm font-medium mb-1">Country</label>
              <input v-model="form.shipping_address.country" required class="input" />
            </div>
          </div>

          <!-- Phone -->
          <div>
            <label class="block text-sm font-medium mb-1">Phone number</label>
            <input
              v-model="form.shipping_address.phone_number"
              required
              aria-invalid="!!errors.phone_number"
              class="input"
              placeholder="Phone number e.g +358..."
            />
            <p v-if="errors.phone_number" class="text-sm text-red-600 mt-1">
              {{ errors.phone_number }}
            </p>
          </div>

          <!-- Save address -->
          <div v-if="authStore.user" class="space-y-2">
            <label class="flex items-center gap-2">
              <input type="checkbox" v-model="saveAddress" />
              <span>Save this address</span>
            </label>

            <label v-if="saveAddress" class="flex items-center gap-2 ml-4">
              <input type="checkbox" v-model="setAsDefault" />
              <span>Set as default</span>
            </label>
          </div>

          <!-- Shipping -->
          <ShippingOptions />

          <!-- Submit -->
          <button
            type="submit"
            :disabled="orderStore.loading || !orderStore.selectedShippingOption"
            class="w-full bg-blue-600 text-white py-2 rounded hover:bg-blue-700 disabled:opacity-50"
          >
            {{ orderStore.loading ? "Processing…" : "Place order" }}
          </button>

          <!-- Messages -->
          <div
            v-if="orderStore.message"
            class="bg-green-100 text-green-700 p-3 rounded text-center"
          >
            {{ orderStore.message }}
          </div>

          <div
            v-if="orderStore.error"
            class="bg-red-100 text-red-700 p-3 rounded text-center"
          >
            {{ orderStore.error }}
          </div>
        </form>

        <!-- RIGHT -->
        <div v-if="!order">
          <CheckoutProducts />
        </div>

        <div v-else>
          <OrderConfirmationComponent />
        </div>
        <div v-if="orderStore.stripe_secret" class="mt-8">
          <StripePaymentForm
            :clientSecret="orderStore.stripe_secret"
            :orderId="orderStore.order.id"
            @paymentSuccess="handlePaymentSuccess"
            @paymentError="handlePaymentError"
          />
        </div>
      </div>
    </main>
  </div>
</template>


<script setup lang="ts">
import { reactive, onMounted, ref, computed } from "vue";
import { useCartStore } from "../stores/cart";
import { useAuthStore } from "../stores/auth";
import { useOrderStore } from "../stores/order";
import { storeToRefs } from "pinia";
import { useAddressStore } from "../stores/address";
import CheckoutProducts from "../components/cart/CheckoutProducts.vue"
import router from "../router";
import ShippingOptions from "../components/ShippingOptions.vue";
import { createPaymentIntent } from "../services/payments";
import StripePaymentForm from "../components/cart/StripePaymentForm.vue";
import OrderConfirmationComponent from "../components/cart/OrderConfirmationComponent.vue";




const saveAddress = ref(false);
const setAsDefault = ref(false);
const message = reactive({ type: "", text: "" });

const isSubmitting = ref(false);
const clientSecret = ref<string | null>(null);
const orderId = ref<number | null>(null);

const cartStore = useCartStore();
//const { cart, loading: cartLoading } = storeToRefs(cartStore);
//const cart = cartStore.cart
const authStore = useAuthStore();
const orderStore = useOrderStore();
const addressStore = useAddressStore();
const order = computed(() => orderStore.order)
const errors = reactive<{ email?: string; phone_number?: string }>({});

const form = reactive({
  email: "",
  first_name: "",
  last_name: "",
  // address_line1: "",
  // address_line2: "",
  // postal_code: "",
  // city: "",
  // country: "",
  // phone_number: "",
  //shipping_option_id: null as number | null,
  shipping_option_id: null as number | null,
  shipping_address: {
    address_line1: "",
    address_line2: "",
    postal_code: "",
    city: "",
    country: "",
    phone_number: "",
  }
});

const geoapifyKey = import.meta.env.VITE_GEOAPIFY_KEY;
const suggestions = ref<{ formatted: string }[]>([]);
const showSuggestions = ref(false);


function handleBlur() {
  window.setTimeout(() => {
    showSuggestions.value = false;
  }, 200);
}


async function fetchSuggestions(query: string) {
  if (query.length < 3) {
    suggestions.value = [];
    return;
  }

  try {
    const response = await fetch(
      `https://api.geoapify.com/v1/geocode/autocomplete?text=${encodeURIComponent(query)}&limit=5&apiKey=${geoapifyKey}`
    );
    const data = await response.json();
    suggestions.value = data.features.map((f: any) => ({
      formatted: f.properties.formatted,
      city: f.properties.city,
      postcode: f.properties.postcode,
      country: f.properties.country,
      address_line1: f.properties.address_line1,
    }));
    showSuggestions.value = true;
  } catch (err) {
    console.error("Geoapify autocomplete failed:", err);
  }
}

function selectSuggestion(suggestion: any) {
  form.shipping_address.address_line1 = suggestion.address_line1 || suggestion.formatted;
  form.shipping_address.city = suggestion.city || "";
  form.shipping_address.postal_code = suggestion.postcode || "";
  form.shipping_address.country = suggestion.country || "";
  showSuggestions.value = false;
}


onMounted(async () => {
  // if (!cartStore.cartloaded) {
  //   await cartStore.loadCart();
  // }
  // if (!orderStore.shippingOptions) {
  //   await orderStore.fetchShippingOptions();
  // }
    if (authStore.user) {
    await addressStore.loadAddress();
    const address = addressStore.defaultAddress;
    form.email = authStore.user.email || "";
    form.first_name = authStore.user.first_name || "";
    form.last_name = authStore.user.last_name || "";
    form.shipping_address.address_line1 = address?.address_line1 || "";
    form.shipping_address.address_line2 = address?.address_line2 || "";
    form.shipping_address.city = address?.city || "";
    form.shipping_address.postal_code = address?.postal_code || "";
    form.shipping_address.country = address?.country || "";
    form.shipping_address.phone_number = address?.phone_number || "";
  }
  if (!orderStore.order) {
    await orderStore.checkPendingOrder();
    if (order?.value?.id) {
      const stripeIntent = await createPaymentIntent(order.value.id)
      orderStore.stripe_secret = stripeIntent.client_secret
    }
  }


});

function goBack() {
  router.push("/cart")
}

function mainPage() {
  router.push("/")
}

function validate() {
  errors.email = "";
  errors.phone_number = "";

  let isValid = true;

  if (!form.email) {
    errors.email = "Email is required";
    isValid = false;
  } else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(form.email)) {
    errors.email = "Invalid email format";
    isValid = false;
  }

  const phone = form.shipping_address.phone_number.trim();
  
  if (!phone) {
    errors.phone_number = "Phone number is required";
    isValid = false;
  } 

  else if (!/^\+[\d\s-]{7,15}$/.test(phone)) { 
    errors.phone_number = "Invalid phone format. Please include country code and only use digits, spaces, or hyphens.";
    isValid = false;
  }

  return isValid;
}

async function submitOrder() {
  message.text = "";
  message.type = "";

  if (!validate()) {
    message.text = "Please fix the highlighted errors.";
    message.type = "error";
    return;
  }
  
  if (!orderStore.selectedShippingOption?.id) {
    console.log("should be logging error")
    message.type = "error";
    message.text = "Please select a shipping option.";
    //orderStore.displayError("Please select a shipping option.")
    return;
  }

  try {
    const result = await orderStore.placeOrder(form);
    message.type = "success";
    
    //message.text = "✅ Proceed to payment!";

    const stripeIntent = await createPaymentIntent(result.id)
    console.log("Stripe Intent: ", stripeIntent)
    orderStore.stripe_secret = stripeIntent.client_secret
    console.log("client secret ", orderStore.stripe_secret)
    orderStore.displayMessage("✅ Proceed to payment!")
    //const result = await orderStore.placeOrder(form);
    message.type = "success";
    //message.text = "✅ Proceed to payment!";

    


    

    // // Save address if requested
    // if (saveAddress.value) {
    //   await addressStore.saveAddress({
    //     ...form.shipping_address,
    //     is_default: setAsDefault.value,
    //     skip_geoapify_check: true,
    //   });
    //   message.text += " Address information saved.";
    // }

    // await cartStore.clearCart();
    // router.push("/order-confirmation")

  } catch (err: any) {
    console.error("Order failed:", err);
    message.type = "error";
    
    let errorText = "❌ Failed to place order. Please try again.";
    
    if (err.response) {
        // Backend returned an error response (4xx, 5xx)
        console.log(err.response)
        errorText = err.response?.data[0] || err.response.data?.shipping_address?.non_field_errors[0] || err.response.data[0] || errorText;
    } else if (err.request) {
        // Request was made but no response received (Network Error / Server Down)
        errorText = "❌ Network error: Could not connect to the server. Please check your internet connection.";
    } 
    // Otherwise, it's a generic JS/other error.

    orderStore.displayError(errorText);
}
}

async function handlePaymentSuccess() {
  if (saveAddress.value) {
    await addressStore.saveAddress({
      ...form.shipping_address,
      is_default: setAsDefault.value,
      skip_geoapify_check: true,
    });
    message.text += " Address information saved.";
    orderStore.displayMessage("Address information saved.")
  }
  cartStore.clearCart();
  orderStore.clearOrder(true); //clearing cart with the timeout so order confirmation can access the cart
  router.push("/order-confirmation");
}

function handlePaymentError(errMsg: string) {
  message.text = errMsg;
}

</script>

<style scoped>
.input {
  @apply border border-gray-300 rounded w-full p-2 focus:ring-2 focus:ring-blue-500 focus:outline-none;
}
</style>
