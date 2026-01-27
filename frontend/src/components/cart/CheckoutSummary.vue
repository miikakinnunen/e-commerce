<!-- src/components/CartSummary.vue -->
<template>
  <div class="flex justify-end">
    <div class="border rounded p-4 w-64 bg-white border-gray-300">
      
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
const shippingPriceDisplay = computed(() => {
    const orderPrice = orderStore.shippingPrice;
    return Number(orderPrice || 0).toFixed(2);
});

const calculateTotal = computed(() => {
  const orderPrice = orderStore.shippingPrice;
  return (Number(orderPrice) + Number(props.itemprices)).toFixed(2);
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