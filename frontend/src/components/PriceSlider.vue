<template>
  <fieldset class="price-slider my-4">
    <legend class="block mb-2 font-semibold text-gray-800">
      Price range (€)
    </legend>

    <!-- Number Inputs -->
    <div class="flex items-center gap-2 mb-2">
      <input
        type="text"
        inputmode="numeric"
        v-model="minInput"
        @blur="commitFromInputs"
        @keyup.enter="commitFromInputs"
        class="w-20 p-1 border rounded text-center"
      />

      <span class="text-gray-500">–</span>

      <input
        type="text"
        inputmode="numeric"
        v-model="maxInput"
        @blur="commitFromInputs"
        @keyup.enter="commitFromInputs"
        class="w-20 p-1 border rounded text-center"
      />

    </div>

    <!-- Range Sliders -->
    <!-- Dual range slider -->
    <div class="relative w-full h-6">
      <!-- Track -->
      <div class="absolute inset-y-2 left-0 right-0 bg-gray-200 rounded-lg"></div>

      <!-- Active range -->
      <div
        class="absolute inset-y-2 bg-blue-500 rounded-lg"
        :style="rangeStyle"
      ></div>

        <!-- Min slider -->
        <input
          type="range"
          :min="HARDCODED_MIN"
          :max="HARDCODED_MAX"
          v-model.number="localMin"
          @input="onMinInput"
          @pointerup="commit"
          @keyup.enter="commit"
          class="range-thumb"
        />

        <input
          type="range"
          :min="HARDCODED_MIN"
          :max="HARDCODED_MAX"
          v-model.number="localMax"
          @input="onMaxInput"
          @pointerup="commit"
          @keyup.enter="commit"
          class="range-thumb"
        />

    </div>

  </fieldset>
</template>

<script setup lang="ts">
import { ref, watch } from "vue";
import { useCatalogStore } from "../stores/catalog";
import { computed } from "vue";

const rangeStyle = computed(() => {
  const minPct =
    ((localMin.value - HARDCODED_MIN) /
      (HARDCODED_MAX - HARDCODED_MIN)) *
    100;

  const maxPct =
    ((localMax.value - HARDCODED_MIN) /
      (HARDCODED_MAX - HARDCODED_MIN)) *
    100;

  return {
    left: `${minPct}%`,
    right: `${100 - maxPct}%`
  };
});



const catalog = useCatalogStore();

const emit = defineEmits<{
  (e: "change", range: { min: number; max: number }): void
}>();

const HARDCODED_MIN = 0;
const HARDCODED_MAX = 70;
const minInput = ref(String(HARDCODED_MIN));
const maxInput = ref(String(HARDCODED_MAX));

const localMin = ref(HARDCODED_MIN);
const localMax = ref(HARDCODED_MAX);


function onMinInput() {
  if (localMin.value >= localMax.value) {
    localMin.value = localMax.value - 1;
  }
  minInput.value = String(localMin.value);
}

function onMaxInput() {
  if (localMax.value <= localMin.value) {
    localMax.value = localMin.value + 1;
  }
  maxInput.value = String(localMax.value);
}


function commitFromInputs() {
  const parsedMin = Number(minInput.value.trim());
  const parsedMax = Number(maxInput.value.trim());

  if (Number.isNaN(parsedMin) || Number.isNaN(parsedMax)) {
    // revert invalid input
    minInput.value = String(localMin.value);
    maxInput.value = String(localMax.value);
    return;
  }

  let min = Math.max(HARDCODED_MIN, Math.min(parsedMin, parsedMax - 1));
  let max = Math.min(HARDCODED_MAX, Math.max(parsedMax, min + 1));

  localMin.value = min;
  localMax.value = max;

  minInput.value = String(min);
  maxInput.value = String(max);

  commit();
}


function commit() {
  emit("change", {
    min: localMin.value,
    max: localMax.value
  });
}


watch(
  () => [catalog.filters?.price_min, catalog.filters?.price_max],
  ([newMin, newMax]) => {
    const min = newMin ?? HARDCODED_MIN;
    const max = newMax ?? HARDCODED_MAX;

    localMin.value = min;
    localMax.value = max;

    minInput.value = String(min);
    maxInput.value = String(max);
  },
  { immediate: true }
);

</script>

<style scoped>
.range-thumb {
  position: absolute;
  inset: 0;
  pointer-events: none;
  appearance: none;
  background: none;
}

.range-thumb::-webkit-slider-thumb {
  pointer-events: auto;
  appearance: none;
  width: 16px;
  height: 16px;
  background-color: #2563eb;
  border-radius: 9999px;
  cursor: pointer;
  border: 2px solid white;
  box-shadow: 0 0 0 1px rgba(0,0,0,0.1);
}


.range-thumb::-moz-range-thumb {
  pointer-events: auto;
  width: 16px;
  height: 16px;
  border-radius: 9999px;
  background-color: #2563eb;
  cursor: pointer;
}

.range-min {
  z-index: 3;
}

.range-max {
  z-index: 4;
}

</style>