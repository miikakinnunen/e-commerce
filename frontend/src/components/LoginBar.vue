<template>
  <div class="relative inline-flex items-center space-x-3" ref="dropdownRef">
    <CartIconButton />

    <!-- Profile Button -->
    <button
      class="p-2 rounded-full bg-white hover:bg-gray-100 focus:ring-2 focus:ring-blue-500"
      @click="toggleDropdown"
      aria-haspopup="menu"
      :aria-expanded="isOpen"
      aria-label="User menu"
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
      role="menu"
      class="absolute right-0 top-full mt-2 bg-white border shadow-md rounded-md flex flex-col z-50"
    >

      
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
        <p class="px-4 py-2 text-gray-700 text-sm bg-blue-500 rounded-md">
          <strong>{{ auth.user.email }} logged in.</strong>
        </p>
        <router-link
          to="/profile"
          role="menuitem"
          @click="closeDropdown"
          class="px-4 py-2 hover:bg-gray-100"
        >
          Profile
        </router-link>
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
          role="menuitem"
          @click="handleLogout"
          class="px-4 py-2 text-left hover:bg-gray-100"
        >
          Logout
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue';
import { useAuthStore } from "../stores/auth";
import { useCartStore } from '../stores/cart';
import CartIconButton from './cart/CartIconButton.vue';
import { onClickOutside } from "@vueuse/core";
import router from '../router';

const dropdownRef = ref(null);
onClickOutside(dropdownRef, closeDropdown);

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
  try {
    const res = await auth.logout();
    cart.clearCart();
    closeDropdown();
    router.push("/")
  } catch (err:any) {
    console.log("Error logging out")
  }
};
</script>
