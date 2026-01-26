<template>
  <tr class="hover:bg-gray-50">
    <!-- Product -->
    <td class="p-3 flex items-center gap-4">
      <img
        :src="item.book.images?.thumbnail ? `https://localhost:8000${item.book.images?.thumbnail}` : (item.book.image_url || notAvailableImage)"
        :alt="`Cover of ${item.book.title}`"
        class="w-20 h-32 object-cover rounded"
      />

      <div>
        <p class="font-medium text-gray-800">
          {{ item.book.title }}
        </p>
      </div>
    </td>

    <!-- Unit Price -->
    <td class="p-3 text-gray-700">
      {{ formatPrice(item.unit_price) }}
    </td>

    <!-- Quantity -->
    <td class="p-3">
      <label class="sr-only" :for="`qty-${item.id}`">
        Quantity for {{ item.book.title }}
      </label>

      <input
        :id="`qty-${item.id}`"
        type="number"
        min="1"
        :value="item.quantity"
        @input="onQtyChange"
        class="border rounded w-16 p-1 text-center focus:outline-none focus:ring-2 focus:ring-blue-400"
        aria-describedby="quantity-help"
      />
    </td>

    <!-- Subtotal -->
    <td class="p-3 text-gray-700">
      {{ formatPrice(item.subtotal) }}
    </td>

    <!-- Remove -->
    <td class="p-3 text-right">
      <button
        @click="$emit('remove', item.id)"
        class="text-red-600 hover:underline"
        :aria-label="`Remove ${item.book.title} from cart`"
      >
        Remove
      </button>
    </td>
  </tr>
</template>


<script setup lang="ts">
import type { CartItem } from "../../services/cart";
import notAvailableImage from "../../assets/not-available.png"

const props = defineProps<{ item: CartItem }>();
const emit = defineEmits(["update", "remove"]);

function onQtyChange(e: Event) {
  const value = parseInt((e.target as HTMLInputElement).value, 10);
  if (value > 0) emit("update", props.item.id, value);
}

function formatPrice(value: string) {
  return `${parseFloat(value).toFixed(2)}€`;
}
</script>
