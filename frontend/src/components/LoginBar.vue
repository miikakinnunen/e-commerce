<template>
  <div class="login-bar">
    <CartIconButton />
    <button class="profile-button" @click="toggleDropdown">
      <svg
        xmlns="http://www.w3.org/2000/svg"
        viewBox="0 0 24 24"
        fill="currentColor"
        class="w-6 h-6"
      >
        <path
          fill-rule="evenodd"
          d="M7.5 6a4.5 4.5 0 1 1 9 0 4.5 4.5 0 0 1-9 0ZM3.751 20.105a8.25 8.25 0 0 1 16.498 0 .75.75 0 0 1-.437.695A18.683 18.683 0 0 1 12 22.5c-2.786 0-5.433-.665-7.772-1.92a.75.75 0 0 1-.437-.695Z"
          clip-rule="evenodd"
        />
      </svg>
    </button>

    <div v-if="isOpen" class="dropdown-menu">
        <div v-if="!auth.user">
            <router-link to="/login" @click="closeDropdown">Log in</router-link>
            <router-link to="/register" @click="closeDropdown">Register</router-link>
        </div>
        <div v-else>
            <p>User <strong>{{ auth.user.email }}</strong> logged in.</p>
            <router-link to="/login" @click="closeDropdown">Profile</router-link>
            <button @click="handleLogout">Logout</button>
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

// Local state for the dropdown menu
const isOpen = ref(false);

/**
 * Toggles the visibility of the dropdown menu.
 */
function toggleDropdown() {
  isOpen.value = !isOpen.value;
}

/**
 * Closes the dropdown (useful after a link is clicked).
 */
function closeDropdown() {
  isOpen.value = false;
}


const handleLogout = async () => {
  await auth.logout();
  cart.clearCart();
};
</script>

<style scoped>
.login-bar {
  position: relative;
  /* Ensure the login bar is positioned correctly in the overall layout */
  display: inline-block;
}

.profile-button {
  background: none;
  border: none;
  cursor: pointer;
  padding: 8px;
  /* Style the SVG icon */
}

.profile-button svg {
  width: 28px;
  height: 28px;
  color: #333; /* Default icon color */
}

.dropdown-menu {
  position: absolute;
  top: 100%; /* Position below the button */
  right: 0;
  background: white;
  border: 1px solid #ddd;
  box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
  padding: 10px 0;
  z-index: 1000; /* Ensure it stays on top */
  min-width: 180px;
  display: flex;
  flex-direction: column;
}

.dropdown-menu a,
.dropdown-menu button {
  padding: 8px 15px;
  text-decoration: none;
  color: #333;
  text-align: left;
  background: none;
  border: none;
  cursor: pointer;
}

.dropdown-menu a:hover,
.dropdown-menu button:hover {
  background-color: #f5f5f5;
}

</style>