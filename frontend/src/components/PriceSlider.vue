<template>
  <fieldset class="price-slider my-4">
    <legend class="block mb-2 font-semibold text-gray-800">
      Price range
    </legend>

    <!-- Number Inputs -->
    <div class="flex items-center gap-2 mb-2">
      <input
        id="min-price"
        type="number"
        v-model.number="localMin"
        @input="emitChange"
        :min="0"
        :max="35"
        class="w-20 p-1 border rounded text-center"
      />
      <span class="text-gray-500">–</span>
      <input
        id="max-price"
        type="number"
        v-model.number="localMax"
        @input="emitChange"
        :min="35"
        :max="70"
        class="w-20 p-1 border rounded text-center"
      />
    </div>

    <!-- Range Sliders -->
    <input
      type="range"
      :min="0"
      :max="35"
      v-model.number="localMin"
      @change="emitChange"
      aria-label="Minimum price"
      class="w-full h-2 bg-gray-200 rounded-lg accent-blue-600 mb-1"
    />
    <input
      type="range"
      :min="35"
      :max="70"
      v-model.number="localMax"
      @change="emitChange"
      aria-label="Maximum price"
      class="w-full h-2 bg-gray-200 rounded-lg accent-blue-600"
    />
  </fieldset>
</template>

<script setup lang="ts">
import { ref, watch } from "vue";
import { useCatalogStore } from "../stores/catalog";

const catalog = useCatalogStore();

const emit = defineEmits<{
  (e: "change", range: { min: number; max: number }): void
}>();

const HARDCODED_MIN = 0;
const HARDCODED_MAX = 70;

const localMin = ref(HARDCODED_MIN);
const localMax = ref(HARDCODED_MAX);

function emitChange() {
  if (localMin.value <= localMax.value) {
    emit("change", { min: localMin.value, max: localMax.value });
  }
}

watch(
  () => [catalog.facets?.price_min, catalog.facets?.price_max],
  ([newMin, newMax]) => {
    if (newMin !== undefined && newMin !== null) localMin.value = newMin;
    if (newMax !== undefined && newMax !== null) localMax.value = newMax;
  }
);
</script>
