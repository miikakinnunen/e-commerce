<template>
  <div class="relative inline-flex items-center space-x-3" ref="dropdownRef">
    <CartIconButton />

    <button
      class="p-2 rounded-full bg-white hover:bg-gray-100 focus:ring-2 focus:ring-gray-500"
      @click="toggleDropdown"
      aria-haspopup="menu"
      :aria-expanded="isOpen"
      aria-label="User menu"
    >
      <svg
        xmlns="http://www.w3.org/2000/svg"
        viewBox="0 0 24 24"
        fill="currentColor"
        class="w-7 h-7 text-gray-700 hover:text-gray-700"
      >
        <path
          fill-rule="evenodd"
          d="M7.5 6a4.5 4.5 0 1 1 9 0 4.5 4.5 0 0 1-9 0ZM3.751 20.105a8.25 8.25 0 0 1 16.498 0 .75.75 0 0 1-.437.695A18.683 18.683 0 0 1 12 22.5c-2.786 0-5.433-.665-7.772-1.92a.75.75 0 0 1-.437-.695Z"
          clip-rule="evenodd"
        />
      </svg>
    </button>

    <div
      v-if="isOpen"
      role="menu"
      class="absolute min-w-48 right-0 top-full mt-2 bg-white border shadow-md rounded-md flex flex-col z-50"
    >
      <div v-if="!auth.user" class="flex flex-col text-neutral-800">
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

      <div v-else class="flex flex-col text-neutral-800">
        <p class="px-4 py-2 text-white text-sm bg-gray-700 truncate">
          <strong>{{ auth.user.email }}</strong>
        </p>
        <router-link
          to="/profile"
          @click="closeDropdown"
          class="px-4 py-2 hover:bg-gray-100"
        >Profile</router-link>
        <router-link
          to="/my-orders"
          @click="closeDropdown"
          class="px-4 py-2 hover:bg-gray-100"
        >My Orders</router-link>
        <div v-if="auth.user.is_superuser" class="hover:bg-gray-100">
          <router-link
            to="/admin"
            @click="closeDropdown"
            class="px-4 py-2 block"
            >Admin Panel</router-link>
        </div>
        <button
          @click="handleLogout"
          class="px-4 py-2 text-left hover:bg-gray-100 border-t"
        >
          Logout
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue';
import { useAuthStore } from "../stores/auth";
import { useCartStore } from '../stores/cart';
import { useOrderStore } from '../stores/order';
import { useUIStore } from "../stores/ui";
import { onClickOutside } from "@vueuse/core";
import CartIconButton from './cart/CartIconButton.vue';
import router from '../router';

const auth = useAuthStore();
const orderStore = useOrderStore();
const cart = useCartStore();
const ui = useUIStore();
const dropdownRef = ref(null);

const isOpen = computed({
  get: () => ui.activeMenu === 'login',
  set: (val) => {
    if (val) ui.openMenu('login');
    else if (ui.activeMenu === 'login') ui.closeAll();
  }
});

function toggleDropdown() {
  isOpen.value = !isOpen.value;
}

function closeDropdown() {
  isOpen.value = false;
}

onClickOutside(dropdownRef, closeDropdown);

const handleLogout = async () => {
  try {
    await auth.logout();
  } catch (err: any) {
    console.error("Server logout failed, forcing local cleanup", err);
  } finally {
    cart.clearCart();
    orderStore.clearOrderStoreState();
    window.location.href = "/";
  }
};
</script>