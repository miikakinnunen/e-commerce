<template>
  <div class="relative incline-block" ref="dropdownRef">
    <button
      class="relative inline-flex items-center justify-center p-2 text-gray-700 hover:text-blue-600 transition bg-white rounded-full"
      @click="toggleDropdown"
      > 
      <svg
        xmlns="http://www.w3.org/2000/svg"
        class="w-6 h-6"
        fill="none"
        viewBox="0 0 24 24"
        stroke="currentColor"
      >
        <path
          stroke-linecap="round"
          stroke-linejoin="round"
          stroke-width="2"
          d="M3 3h2l.4 2M7 13h10l4-8H5.4M7 13L5.4 5M7 13l-2 9m0 0h14m-14 0a2 2 0 104 0m10 0a2 2 0 104 0"
        />
      </svg>
      <span
        v-if="cartStore.itemCount > 0"
        class="absolute -top-1 -right-1 bg-red-600 text-white text-xs rounded-full px-1.5 py-0.5"
      >
        {{ cartStore.itemCount }}
      </span>
      </button>

      <div
        v-if="isOpen"
        class="absolute right-0 top-full mt-2 w-[90vw] sm:w-[450px] bg-white border border-gray-200 shadow-xl rounded-lg flex flex-col z-50 overflow-hidden"
      >
        <div class="max-h-[60vh] overflow-y-auto p-2 sm:p-4">
          <div class="hidden sm:grid grid-cols-5 gap-2 border-b pb-2 mb-2 text-xs font-semibold text-gray-500 uppercase">
            <div class="col-span-2">Product</div>
            <div class="text-center">Price</div>
            <div class="text-center">Qty</div>
            <div class="text-right">Total</div>
          </div>

          <div class="flex flex-col gap-4">
            <QuickCartComponent
              v-for="item in cart.items"
              :key="item.id"
              :item="item"
              @update="updateItem"
              @remove="removeItem"
            />
          </div>
        </div>

        <div class="p-4 bg-gray-50 border-t border-gray-100">
          <button @click="goToCart" class="w-full rounded-lg bg-blue-600 py-3 text-white font-bold hover:bg-blue-700">
            Proceed to cart
          </button>

        </div>
      </div>
    <!-- <router-link
      to="/cart"
      class="relative inline-flex items-center justify-center p-2 text-gray-700 hover:text-blue-600 transition bg-white rounded-full"
    >
      <svg
        xmlns="http://www.w3.org/2000/svg"
        class="w-6 h-6"
        fill="none"
        viewBox="0 0 24 24"
        stroke="currentColor"
      >
        <path
          stroke-linecap="round"
          stroke-linejoin="round"
          stroke-width="2"
          d="M3 3h2l.4 2M7 13h10l4-8H5.4M7 13L5.4 5M7 13l-2 9m0 0h14m-14 0a2 2 0 104 0m10 0a2 2 0 104 0"
        />
      </svg>

      <span
        v-if="cartStore.itemCount > 0"
        class="absolute -top-1 -right-1 bg-red-600 text-white text-xs rounded-full px-1.5 py-0.5"
      >
        {{ cartStore.itemCount }}
      </span>
    </router-link> -->
  </div>
</template>

<script setup lang="ts">
import { useCartStore } from "../../stores/cart";
import { ref, computed, onMounted } from 'vue';
import { storeToRefs } from "pinia";
import {  useRouter } from "vue-router";
import QuickCartComponent from "./QuickCartComponent.vue";
import { useUIStore } from "../../stores/ui";
import { onClickOutside } from "@vueuse/core";
// import { onClickOutside } from "@vueuse/core";

// const dropdownRef = ref(null);
// onClickOutside(dropdownRef, closeDropdown);

const cartStore = useCartStore();
const { cart } = storeToRefs(cartStore);
const router = useRouter();
const dropdownRef = ref(null);
const ui = useUIStore();
const isOpen = computed({
  get: () => ui.activeMenu === 'cart',
  set: (val) => {
    if (val) ui.openMenu('cart');
    else if (ui.activeMenu === 'cart') ui.closeAll();
  }
});

onMounted(async () => {
  await cartStore.loadCart();
});

function toggleDropdown() {
  isOpen.value = !isOpen.value;
}
async function updateItem(itemId: number, qty: number) {
  await cartStore.updateItem(itemId, qty);
}

async function removeItem(itemId: number) {
  await cartStore.removeItem(itemId);
}

onClickOutside(dropdownRef, closeDropdown);

function closeDropdown() {
  isOpen.value = false;
}

function goToCart() {
  router.push("/cart")
  isOpen.value = false
}
</script>
