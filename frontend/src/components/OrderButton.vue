<template>
  <div class="order-bar relative font-semibold text-gray-800" ref="dropdownRef">
    <button
      :class="isOpen ? 'order-button bg-gray-200 rounded-md border p-2 border-gray-400' : 'order-button bg-gray-200 rounded-md p-2 '"
      @click="toggleDropdown"
      @keydown.enter.prevent="toggleDropdown"
      @keydown.space.prevent="toggleDropdown"
      @keydown.esc="closeDropdown"
      aria-haspopup="listbox"
      :aria-expanded="isOpen"
      aria-label="Order books"
    >
      Order by: {{ orderValue }}
    </button>

    <ul
      v-if="isOpen"
      class="order-menu absolute mt-2 bg-white border rounded shadow"
      role="listbox"
    >
      <li v-for="opt in options" :key="opt.value">
        <button
          class="block w-full text-left px-3 py-2 hover:bg-gray-100"
          role="option"
          @click="updateOrder(opt.value)"
        >
          {{ opt.label }}
        </button>
      </li>
    </ul>
  </div>
</template>


<script setup lang="ts">
import { useCatalogStore } from "../stores/catalog";
import { ref, watch } from "vue";
import { onClickOutside } from "@vueuse/core";

const catalog = useCatalogStore();
const isOpen = ref(false);
const orderValue = ref("price");

const options = [
  { value: "price", label: "Price" },
  { value: "title", label: "Title" },
  { value: "relevance", label: "Relevance" },
];



const dropdownRef = ref(null);
onClickOutside(dropdownRef, closeDropdown);


function toggleDropdown() {
  isOpen.value = !isOpen.value;
}

function closeDropdown() {
  isOpen.value = false;
}

function updateOrder(value: string) {
  orderValue.value = value;
  catalog.setFilter("ordering", value);
  closeDropdown();
}

watch(
  () => catalog.filters.ordering,
  (ordering) => {
    if (!ordering) {
      orderValue.value = "price";
      closeDropdown();
    }
  }
);
</script>

