<template>
  <div class="container mx-auto p-6">

    <button
      @click="goBack"
      class="mb-4 px-3 py-1.5 rounded-lg bg-gray-100 border border-gray-300 text-sm hover:bg-gray-200 transition"
    >
      ← Back
    </button>

    <button
      @click="mainPage"
      class="mb-4 px-3 py-1.5 rounded-lg bg-gray-100 border border-gray-300 text-sm hover:bg-gray-200 transition"
    >
      Back to Main Page
    </button>


    <h1 class="text-2xl font-bold mb-4">Checkout</h1>
    
    <div class="grid md:grid-cols-2 gap-8">
      <!-- Left: User and Address Form -->
      <form v-if="!order" @submit.prevent="submitOrder" class="space-y-4">
        <h2 class="text-xl font-semibold">Shipping Information</h2>

        <div class="grid grid-cols-2 gap-4">
          <input
            v-model="form.first_name"
            type="text"
            placeholder="First Name"
            required
            class="border border-gray-300 rounded w-full p-2 focus:ring-2 focus:ring-blue-500 focus:outline-none"
          />
          <input
            v-model="form.last_name"
            type="text"
            placeholder="Last Name"
            required
            class="border border-gray-300 rounded w-full p-2 focus:ring-2 focus:ring-blue-500 focus:outline-none"
          />
        </div>

        <input
          v-model="form.email"
          type="email"
          placeholder="Email"
          required
          class="border border-gray-300 rounded w-full p-2 focus:ring-2 focus:ring-blue-500 focus:outline-none"
        />
        <p v-if="errors.email" class="error">{{ errors.email }}</p>

        <div class="relative">
          <input
            v-model="form.shipping_address.address_line1"
            type="text"
            placeholder="Building address e.g Maaherrantie 5"
            required
            @input="fetchSuggestions(form.shipping_address.address_line1)"
            @focus="showSuggestions = suggestions.length > 0"
            @blur="() => handleBlur()"
            class="border border-gray-300 rounded w-full p-2 focus:ring-2 focus:ring-blue-500 focus:outline-none"
          />
          <ul
            v-if="showSuggestions"
            class="absolute z-10 bg-white border border-gray-200 rounded shadow-md w-full max-h-48 overflow-auto mt-1"
          >
            <li
              v-for="(s, index) in suggestions"
              :key="index"
              @click="selectSuggestion(s)"
              class="p-2 hover:bg-gray-100 cursor-pointer text-sm"
            >
              {{ s.formatted }}
            </li>
          </ul>
        </div>

        <input
          v-model="form.shipping_address.address_line2"
          type="text"
          placeholder="Appartment address e.g B 23"
          class="border border-gray-300 rounded w-full p-2 focus:ring-2 focus:ring-blue-500 focus:outline-none"
        />

        <div class="grid grid-cols-3 gap-4">
          <input
            v-model="form.shipping_address.postal_code"
            type="text"
            placeholder="Postal Code"
            required
            class="border border-gray-300 rounded w-full p-2 focus:ring-2 focus:ring-blue-500 focus:outline-none"
          />
          <input
            v-model="form.shipping_address.city"
            type="text"
            placeholder="City"
            required
            class="border border-gray-300 rounded w-full p-2 focus:ring-2 focus:ring-blue-500 focus:outline-none"
          />
          <input
            v-model="form.shipping_address.country"
            type="text"
            placeholder="Country"
            required
            class="border border-gray-300 rounded w-full p-2 focus:ring-2 focus:ring-blue-500 focus:outline-none"
          />
          <input
            v-model="form.shipping_address.phone_number"
            type="text"
            placeholder="Phone number e.g +358..."
            required
            class="border border-gray-300 rounded w-full p-2 focus:ring-2 focus:ring-blue-500 focus:outline-none"
          />
          
        </div>
        <p v-if="errors.phone_number" class="error justify-center rounded p-3 text-center bg-red-100 text-md font-bold mt-4 text-red-500">{{ errors.phone_number }}</p>

        <div v-if=authStore.user class="space-y-2">
          <label class="flex items-center space-x-2">
            <input type="checkbox" v-model="saveAddress" class="accent-blue-600" />
            <span>Save this address for future checkouts</span>
          </label>

          <label v-if="saveAddress" class="flex items-center space-x-2 ml-4">
            <input type="checkbox" v-model="setAsDefault" class="accent-blue-600" />
            <span>Set as default address</span>
          </label>
        </div>

        
        <ShippingOptions />
        


        <button
          type="submit"
          :disabled="orderStore.loading"
          class="w-full bg-blue-600 text-white py-2 rounded hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
        >
          {{ orderStore.loading ? "Processing..." : "Place Order" }}
        </button>

        <div v-if="message.text" :class="[
          'mt-4 p-3 rounded text-center',
          message.type === 'success' ? 'bg-green-100 text-green-700' :
          message.type === 'error' ? 'bg-red-100 text-red-700' :
          ''
        ]">
          {{ message.text }}
        </div>

        <div v-if="orderStore.message" class="flex justify-center rounded p-3 text-center bg-green-100 text-md font-bold mt-4 text-green-500">{{ orderStore.message }}</div>

        <!-- Remove this in finished product -->
        <div v-if="orderStore.error" class="flex justify-center rounded p-3 text-center bg-red-100 text-md font-bold mt-4 text-red-500">{{ orderStore.error }}</div>

        
      </form>
      <div v-if="!order">
        <CheckoutProducts />
      </div>
      <div v-else>
        <OrderConfirmationComponent />
      </div>

      <!-- Stripe Payment Element appears here after order creation -->
      <div v-if="orderStore.stripe_secret" class="mt-8">
        <StripePaymentForm
          :clientSecret="orderStore.stripe_secret"
          :orderId="orderStore.order.id"
          @paymentSuccess="handlePaymentSuccess"
          @paymentError="handlePaymentError"
        />
      </div>
      
      <!-- Right: Cart Summary 
      <div>
        <h2 class="text-xl font-semibold mb-3">Order Summary</h2>

        <div v-if="cartLoading" class="text-center py-6 text-gray-500">
          Loading cart...
        </div>

        <div v-else-if="cart.items.length"> 
          <div
            v-for="item in cart.items"
            :key="item.id"
            class="flex justify-between mb-2"
          >
            <span>{{ item.book.title }} (x{{ item.quantity }})</span>
            <span>€{{ (Number(item.book.price) * item.quantity).toFixed(2) }}</span>
          </div>
          <hr class="my-3" />
          <div class="flex justify-between font-semibold">
            <span>Total:</span>
            <span>€{{ cart.total }}</span>
          </div>
        </div>

        <div v-else>
          <p>Your cart is empty.</p>
        </div>
      </div>
      -->
    </div>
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
