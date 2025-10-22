<!-- src/components/CartSummary.vue -->
<template>
  <div class="flex justify-end">
    <div class="border rounded p-4 w-64">
      <p class="flex justify-between text-lg font-medium mb-2">
        <span>Total:</span>
        <span>{{ formatPrice(total) }}</span>
      </p>

    </div>
  </div>
</template>

<script setup lang="ts">


const props = defineProps<{ total: string }>();

function formatPrice(value: string) {
  return `${parseFloat(value).toFixed(2)} €`;
}

</script>
