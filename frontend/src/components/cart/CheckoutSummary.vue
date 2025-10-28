<!-- src/components/CartSummary.vue -->
<template>
  <div class="flex justify-end">
    <div class="border rounded p-4 w-64">
      
      <p class="flex justify-between text-lg font-medium mb-2">
        <span>Items:</span>
        <span>{{ formatPrice(itemprices) }}</span>
      </p>
      <p class="flex justify-between text-lg font-medium mb-2">
        <span>Shipping:</span>
        <span>{{ shippingPriceDisplay }}€</span> 
      </p>
      <p class="flex justify-between text-lg font-medium mb-2">
        <span>Total:</span>
        <span>{{ calculateTotal }}€</span> 
      </p>
    </div>
  </div>
</template>

<script setup lang="ts">
import { useOrderStore } from "../../stores/order";
import { onMounted, computed, toRaw } from "vue"; // <-- Import computed



const orderStore = useOrderStore();
// Use a computed property to safely pull the shipping price from the store's getter.
// Assuming your store has a getter named `selectedShippingPrice` (from the last example):
const shippingPriceDisplay = computed(() => {
    // 1. Get the raw string/number value from the getter
    const orderPrice = orderStore.selectedShippingOption.price;
    // 2. Safely ensure it's a number and format it
    return Number(orderPrice || 0).toFixed(2);
});

const calculateTotal = computed(() => {
  const orderPrice = orderStore.selectedShippingOption.price;
  return Number(orderPrice) + Number(props.itemprices)
})


const props = defineProps<{ itemprices: string }>();

function formatPrice(value: string) {
    // Your logging shows the problem: orderPrice is an object, not a value.
    // console.log("koira", orderPrice) 
    
    // Logging the computed value's raw state is helpful for debugging:
    // console.log("Selected Price:", toRaw(orderStore.selectedShippingPrice));

    // Your original total formatting remains here:
    return `${parseFloat(value).toFixed(2)} €`;
}
</script>