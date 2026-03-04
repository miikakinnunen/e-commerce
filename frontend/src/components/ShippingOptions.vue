<template>
  <section
    class="space-y-4"
    aria-labelledby="shipping-options-title"
  >
    <h2
      id="shipping-options-title"
      class="text-xl font-semibold  text-gray-700"
    >
      Shipping options
    </h2>

    <!-- Loading -->
    <p
      v-if="orderStore.shippingOptionsLoading"
      class="text-gray-500"
      role="status"
      aria-live="polite"
    >
      Loading shipping options…
    </p>

    <!-- Options -->
    <fieldset
      v-else-if="orderStore.shippingOptions?.length"
      class="space-y-3"
      role="radiogroup"
      aria-describedby="shipping-help"
    >
      <legend class="sr-only">
        Choose a shipping method
      </legend>

      <p id="shipping-help" class="sr-only">
        Select one shipping option to continue checkout
      </p>

      <label
        v-for="option in orderStore.shippingOptions"
        :key="option.id"
        :class="[
          'flex items-center justify-between gap-4 p-4 border rounded-lg cursor-pointer transition',
          currentSelectedId === option.id
            ? 'border-gray-900 ring-2 ring-gray-100 bg-gray-50'
            : 'border-gray-300 hover:border-gray-400'
        ]"
      >
        <div class="flex items-start gap-3">
          <input
            type="radio"
            name="shipping_option"
            :value="option.id"
            :checked="currentSelectedId === option.id"
            class="mt-1 accent-gray-800"
            @change="selectOption(option)"
          />

          <div>
            <p class="font-medium text-gray-800">
              {{ option.name }}
              <span class="text-sm text-gray-500">
                ({{ option.estimated_days }} days)
              </span>
            </p>

            <p class="text-sm text-gray-600">
              {{ option.description }}
            </p>
          </div>
        </div>

        <span class="font-semibold text-gray-800">
          €{{ Number(option.price).toFixed(2) }}
        </span>
      </label>
    </fieldset>

    <!-- No options -->
    <p v-else class="text-red-600">
      No shipping options available.
    </p>
  </section>
</template>

<script setup lang="ts">
import { onMounted, computed } from "vue";
import { useOrderStore } from "../stores/order";
import { storeToRefs } from "pinia";

const orderStore = useOrderStore();
const { selectedShippingOption } = storeToRefs(orderStore);

const currentSelectedId = computed(() => {
  return selectedShippingOption.value?.id ?? null;
});

onMounted(async () => {
  if (!orderStore.shippingOptions.length) {
    await orderStore.fetchShippingOptions();
  }
});

function selectOption(option: any) {
  orderStore.selectShippingOption(option);
}
</script>
