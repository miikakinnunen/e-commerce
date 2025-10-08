<template>
  <div class="order-bar">
    <button class="order-button" @click="toggleDropdown">
      Order by: {{ orderValue }}
    </button>

    <div v-if="isOpen" class="order-menu">
      <button @click="updateOrder('price')">Price</button>
      <button @click="updateOrder('title')">Title</button>
      <button @click="updateOrder('relevance')">Relevance</button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { useCatalogStore } from '../stores/catalog';
import { ref, watch } from 'vue';

const catalog = useCatalogStore();
const isOpen = ref(false);
const orderValue = ref("price");

function toggleDropdown() {
  isOpen.value = !isOpen.value;
}

function closeDropdown() {
  isOpen.value = false;
}

watch(
  () => catalog.filters.ordering,
  (ordering) => {
    if (!ordering) {
      orderValue.value = "price";
      isOpen.value = false;
    }
  }
);



function updateOrder(name: string) {
  orderValue.value = name;          // Update the label
  catalog.setFilter("ordering", name)           // Store method to apply sorting
  closeDropdown();
}
</script>
