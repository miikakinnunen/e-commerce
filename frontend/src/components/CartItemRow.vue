<!-- src/components/CartItemRow.vue -->
<template>
  <tr class="hover:bg-gray-50">
    <td class="p-3 flex items-center gap-4">
      <img
        :src="item.book.image || notAvailableImage"
        alt="Book cover"
        class="cover"
      />
      <div>
        <p class="font-medium">{{ item.book.title }}</p>
      </div>
    </td>

    <td class="p-3 text-gray-700">{{ formatPrice(item.unit_price) }}</td>

    <td class="p-3">
      <input
        type="number"
        min="1"
        :value="item.quantity"
        @input="onQtyChange($event)"
        class="border rounded w-16 p-1 text-center"
      />
    </td>

    <td class="p-3 text-gray-700">{{ formatPrice(item.subtotal) }}</td>

    <td class="p-3 text-right">
      <button @click="$emit('remove', item.id)" class="text-red-500 hover:underline">
        Remove
      </button>
    </td>
  </tr>
</template>

<script setup lang="ts">
import type { CartItem } from "../services/cart";
import notAvailableImage from "../assets/not-available.png";

const props = defineProps<{ item: CartItem }>();
const emit = defineEmits(["update", "remove"]);

function onQtyChange(e: Event) {
  const value = parseInt((e.target as HTMLInputElement).value, 10);
  if (value > 0) emit("update", props.item.id, value);
}

function formatPrice(value: string) {
  return `${parseFloat(value).toFixed(2)} €`;
}
</script>

<style scoped>
.cover { width:96px; height:140px; object-fit:cover; }
</style>
