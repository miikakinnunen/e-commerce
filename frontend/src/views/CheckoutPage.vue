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
      <form @submit.prevent="submitOrder" class="space-y-4">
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

        <input
          v-model="form.address_line1"
          type="text"
          placeholder="Address Line 1"
          required
          class="border border-gray-300 rounded w-full p-2 focus:ring-2 focus:ring-blue-500 focus:outline-none"
        />
        <input
          v-model="form.address_line2"
          type="text"
          placeholder="Address Line 2"
          class="border border-gray-300 rounded w-full p-2 focus:ring-2 focus:ring-blue-500 focus:outline-none"
        />

        <div class="grid grid-cols-3 gap-4">
          <input
            v-model="form.postal_code"
            type="text"
            placeholder="Postal Code"
            required
            class="border border-gray-300 rounded w-full p-2 focus:ring-2 focus:ring-blue-500 focus:outline-none"
          />
          <input
            v-model="form.city"
            type="text"
            placeholder="City"
            required
            class="border border-gray-300 rounded w-full p-2 focus:ring-2 focus:ring-blue-500 focus:outline-none"
          />
          <input
            v-model="form.country"
            type="text"
            placeholder="Country"
            required
            class="border border-gray-300 rounded w-full p-2 focus:ring-2 focus:ring-blue-500 focus:outline-none"
          />
          <input
            v-model="form.phone_number"
            type="text"
            placeholder="Phone number"
            required
            class="border border-gray-300 rounded w-full p-2 focus:ring-2 focus:ring-blue-500 focus:outline-none"
          />
        </div>

        <div class="space-y-2">
          <label class="flex items-center space-x-2">
            <input type="checkbox" v-model="saveAddress" class="accent-blue-600" />
            <span>Save this address for future checkouts</span>
          </label>

          <label v-if="saveAddress" class="flex items-center space-x-2 ml-4">
            <input type="checkbox" v-model="setAsDefault" class="accent-blue-600" />
            <span>Set as default address</span>
          </label>
        </div>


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

        
      </form>
      <div>
        <CheckoutProducts />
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
import { reactive, onMounted, ref } from "vue";
import { useCartStore } from "../stores/cart";
import { useAuthStore } from "../stores/auth";
import { useOrderStore } from "../stores/order";
import { storeToRefs } from "pinia";
import { useAddressStore } from "../stores/address";
import CheckoutProducts from "../components/cart/CheckoutProducts.vue"
import router from "../router";



const saveAddress = ref(false);
const setAsDefault = ref(false);
const message = reactive({ type: "", text: "" });

const cartStore = useCartStore();
const { cart, loading: cartLoading } = storeToRefs(cartStore);
//const cart = cartStore.cart
const authStore = useAuthStore();
const orderStore = useOrderStore();
const addressStore = useAddressStore();

const form = reactive({
  email: "",
  first_name: "",
  last_name: "",
  address_line1: "",
  address_line2: "",
  postal_code: "",
  city: "",
  country: "",
  phone_number: "",
});

onMounted(async () => {
  // if (!cartStore.cartloaded) {
  //   await cartStore.loadCart();
  // }
  
  if (authStore.user) {
    await addressStore.loadAddress();
    const address = addressStore.defaultAddress;
    form.email = authStore.user.email || "";
    form.first_name = authStore.user.first_name || "";
    form.last_name = authStore.user.last_name || "";
    form.address_line1 = address?.address_line1 || "";
    form.address_line2 = address?.address_line2 || "";
    form.city = address?.city || "";
    form.postal_code = address?.postal_code || "";
    form.country = address?.country || "";
    form.phone_number = address?.phone_number || "";
  }
});

function goBack() {
  router.push("/cart")
}

function mainPage() {
  router.push("/")
}

async function submitOrder() {
  message.text = "";
  message.type = "";

  try {
    const result = await orderStore.placeOrder(form);
    message.type = "success";
    message.text = "✅ Your order was placed successfully!";

    // Clear cart both locally and on backend
    await cartStore.clearCart();

    // Save address if requested
    if (saveAddress.value) {
      await addressStore.saveAddress({
        ...form,
        is_default: setAsDefault.value,
      });
      message.text += " Address information saved.";
    }

  } catch (err: any) {
    console.error("Order failed:", err);
    message.type = "error";
    message.text = err?.response?.data?.detail || "❌ Failed to place order. Please try again.";
  }
}

</script>
