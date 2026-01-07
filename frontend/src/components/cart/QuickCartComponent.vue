<template>
  <div class="grid grid-cols-12 sm:grid-cols-5 gap-2 items-center  border-b border-gray-100 hover:bg-gray-50 transition-colors">
    
    <div class="col-span-12 sm:col-span-2 flex items-center  justify-between">
      <!-- <img
        :src="item.book.image || notAvailableImage"
        alt="Book cover"
        class="w-16 h-20 sm:w-20 sm:h-28 object-cover rounded shadow-sm"
      /> -->
      <div class="flex flex-col">
        <p class="font-medium text-gray-800 leading-tight">{{ item.book.title }}</p>
        <span class="sm:hidden text-sm text-gray-500 mt-1">{{ formatPrice(item.unit_price) }} each</span>
      </div>
    </div>

    <div class="hidden sm:block text-gray-700 text-center">
      {{ formatPrice(item.unit_price) }}
    </div>

    <div class="col-span-6 sm:col-span-1 flex items-center justify-start sm:justify-center gap-2">
      <span class="sm:hidden text-xs text-gray-400 uppercase">Qty:</span>
      <input
        type="number"
        min="1"
        :value="item.quantity"
        @input="onQtyChange($event)"
        class="border rounded w-12 sm:w-16 p-1 text-center focus:outline-none focus:ring-2 focus:ring-blue-400"
      />
    </div>

    <div class="col-span-6 sm:col-span-1 flex flex-col sm:items-end justify-center text-right">
      <span class="text-gray-800 font-semibold sm:font-normal">
        {{ formatPrice(item.subtotal) }}
      </span>
      <button
        @click="$emit('remove', item.id)"
        class="text-red-500 text-xs hover:underline mt-1"
      >
        Remove
      </button>
    </div>
  </div>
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
