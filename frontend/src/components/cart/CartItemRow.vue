<template>
  <tr class="hover:bg-gray-50">
    <!-- Book Info -->
    <td class="p-3 flex items-center gap-4">
      <img
        :src="item.book.image || notAvailableImage"
        alt="Book cover"
        class="w-24 h-36 object-cover rounded"
      />
      <div>
        <p class="font-medium text-gray-800">{{ item.book.title }}</p>
      </div>
    </td>

    <!-- Unit Price -->
    <td class="p-3 text-gray-700">{{ formatPrice(item.unit_price) }}</td>

    <!-- Quantity Input -->
    <td class="p-3">
      <input
        type="number"
        min="1"
        :value="item.quantity"
        @input="onQtyChange($event)"
        class="border rounded w-16 p-1 text-center focus:outline-none focus:ring-2 focus:ring-blue-400"
      />
    </td>

    <!-- Subtotal -->
    <td class="p-3 text-gray-700">{{ formatPrice(item.subtotal) }}</td>

    <!-- Remove Button -->
    <td class="p-3 text-right">
      <button
        @click="$emit('remove', item.id)"
        class="text-red-500 hover:underline"
      >
        Remove
      </button>
    </td>
  </tr>
</template>

<script setup lang="ts">
import type { CartItem } from "../../services/cart";
import notAvailableImage from "../../assets/not-available.png";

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
