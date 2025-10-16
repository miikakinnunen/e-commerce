<template>
  <button
    class="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition"
    :disabled="loading"
    @click="addItemToCart"
  >
    <span v-if="!loading">Add to Cart</span>
    <span v-else>Adding...</span>
  </button>
</template>

<script setup lang="ts">
import { ref } from "vue";
import { useCartStore } from "../../stores/cart";

const props = defineProps<{
  bookId: number;
  quantity?: number;
}>();

const cartStore = useCartStore();
const loading = ref(false);

async function addItemToCart() {
  loading.value = true;
  try {
    await cartStore.addItem(props.bookId, props.quantity || 1);
  } finally {
    loading.value = false;
  }
}
</script>
