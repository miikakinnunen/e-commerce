<template>
  <div class="space-y-4">
    <h2 class="text-xl font-semibold">Shipping Options</h2>

    <!-- Loading State -->
    <div v-if="orderStore.shippingOptionsLoading" class="text-gray-500">
      Loading shipping options...
    </div>

    <!-- Options List -->
    <div v-else-if="orderStore.shippingOptions && orderStore.shippingOptions.length">
      <div
        v-for="option in orderStore.shippingOptions"
        :key="option.id"
        @click="selectOption(option)"
        :class="[
          'p-3 border rounded-lg cursor-pointer transition',
          // CRITICAL: Compare using the computed ID from the store
          currentSelectedId === option.id
            ? 'border-blue-500 ring-2 ring-blue-200 bg-blue-50'
            : 'border-gray-300 hover:border-gray-400'
        ]"
      >
        <label class="flex justify-between items-center w-full cursor-pointer">
          <div class="flex items-center space-x-3">
            <input
              type="radio"
              name="shipping_option"
              :value="option.id"
              :checked="currentSelectedId === option.id"
              class="accent-blue-600"
              @change="selectOption(option)"
            />
            <div>
              <p class="font-medium">{{ option.name }} ({{ option.estimated_days }} days)</p>
              <p class="text-sm text-gray-600">{{ option.description }}</p>
            </div>
          </div>
          <span class="font-semibold">€{{ Number(option.price).toFixed(2) }}</span>
        </label>
      </div>
    </div>

    <!-- No Options -->
    <div v-else class="text-red-500">
      No shipping options available.
    </div>
  </div>
</template>

<script setup lang="ts">
import { useOrderStore } from "../stores/order";
import { onMounted, computed } from "vue";
import { storeToRefs } from "pinia";

// 1. REMOVE PROPS AND EMITS: The store is now the Single Source of Truth
// const props = defineProps<{ selectedOptionId: number | null }>();
// const emit = defineEmits(["update:selectedOption"]);


const orderStore = useOrderStore();

// 2. Extract the reactive object from the store
// We use storeToRefs to extract the state property we need to track
const { selectedShippingOption } = storeToRefs(orderStore);


// 3. Use a computed property to safely extract the ID
// This is necessary because selectedShippingOption can be NULL initially.
const currentSelectedId = computed(() => {
    return selectedShippingOption.value?.id || null;
});


onMounted(async () => {
    // Check if options are loaded, and if not, load them.
    if (!orderStore.shippingOptions.length) {
        await orderStore.fetchShippingOptions();
    }
});

function selectOption(option: any) {
    // Only update the store (no need to talk to the parent component)
    orderStore.selectShippingOption(option);
}
</script>