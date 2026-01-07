<template>
  <div class="relative inline-flex items-center space-x-3">
    <CartIconButton />

    <!-- Profile Button -->
    <button
      class="p-2 rounded-full hover:bg-gray-100 transition-colors bg-white"
      @click="toggleDropdown"
    >
      <svg
        xmlns="http://www.w3.org/2000/svg"
        viewBox="0 0 24 24"
        fill="currentColor"
        class="w-7 h-7 text-gray-700 hover:text-blue-700"
      >
        <path
          fill-rule="evenodd"
          d="M7.5 6a4.5 4.5 0 1 1 9 0 4.5 4.5 0 0 1-9 0ZM3.751 20.105a8.25 8.25 0 0 1 16.498 0 .75.75 0 0 1-.437.695A18.683 18.683 0 0 1 12 22.5c-2.786 0-5.433-.665-7.772-1.92a.75.75 0 0 1-.437-.695Z"
          clip-rule="evenodd"
        />
      </svg>
    </button>

    <!-- Dropdown Menu -->
    <div
      v-if="isOpen"
      class="absolute right-0 top-full mt-2 w-auto bg-white border border-gray-200 shadow-md rounded-md flex flex-col z-50"
    >
      <div v-if="auth.user?.is_superuser">asdfa</div>
      <div v-if="!auth.user" class="flex flex-col">
        <router-link
          to="/login"
          @click="closeDropdown"
          class="px-4 py-2 hover:bg-gray-100"
        >Log in</router-link>
        <router-link
          to="/register"
          @click="closeDropdown"
          class="px-4 py-2 hover:bg-gray-100"
        >Register</router-link>
      </div>

      <div v-else class="flex flex-col">
        <p class="px-4 py-2 text-gray-700 text-sm">
          User <strong>{{ auth.user.email }}</strong> logged in.
        </p>
        <router-link
          to="/profile"
          @click="closeDropdown"
          class="px-4 py-2 hover:bg-gray-100 text-left"
        >Profile</router-link>
        <router-link
          to="/my-orders"
          @click="closeDropdown"
          class="px-4 py-2 hover:bg-gray-100"
        >My Orders</router-link>
        <div v-if="auth.user.is_superuser" class="py-2 hover:bg-gray-100">
          <router-link
            to="/admin"
            @click="closeDropdown"
            class="px-4 py-2 hover:bg-gray-100"
            >Admin Panel</router-link>

        </div>
        <button
          @click="handleLogout"
          class="px-4 py-2 text-left hover:bg-gray-100"
        >Logout</button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue';
import { useAuthStore } from "../stores/auth";
import { useCartStore } from '../stores/cart';
import CartIconButton from './cart/CartIconButton.vue';

const auth = useAuthStore();
const cart = useCartStore();
const isOpen = ref(false);

function toggleDropdown() {
  isOpen.value = !isOpen.value;
}

function closeDropdown() {
  isOpen.value = false;
}

const handleLogout = async () => {
  await auth.logout();
  cart.clearCart();
  closeDropdown();
};
</script>
