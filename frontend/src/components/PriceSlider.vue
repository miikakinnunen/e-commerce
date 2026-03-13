<template>
  <fieldset class="my-2">
    <legend class="block mb-3 text-xs font-semibold tracking-widest text-gray-700 uppercase">
      Price range (€)
    </legend>

    <!-- Number inputs -->
    <div class="flex items-center gap-2 mb-4">
      <div class="relative flex-1">
        <span class="absolute left-2.5 top-1/2 -translate-y-1/2 text-sm text-gray-700">€</span>
        <input
          type="text"
          inputmode="numeric"
          v-model="minInput"
          @blur="commitFromInputs"
          @keyup.enter="commitFromInputs"
          aria-label="Minimum price"
          class="w-full pl-6 pr-2 py-1.5 text-md text-gray-700 bg-white border border-gray-200 rounded-lg text-center focus:outline-none focus:ring-2 focus:ring-violet-300 transition"
        />
      </div>

      <span class="text-gray-300 text-sm flex-shrink-0">—</span>

      <div class="relative flex-1">
        <span class="absolute left-2.5 top-1/2 -translate-y-1/2 text-sm text-gray-700">€</span>
        <input
          type="text"
          inputmode="numeric"
          v-model="maxInput"
          @blur="commitFromInputs"
          @keyup.enter="commitFromInputs"
          aria-label="Maximum price"
          class="w-full pl-6 pr-2 py-1.5 text-md text-gray-700 bg-white border border-gray-200 rounded-lg text-center focus:outline-none focus:ring-2 focus:ring-violet-300 transition"
        />
      </div>
    </div>

    <!-- Dual range slider -->
    <div class="relative w-full h-5">
      <!-- Track -->
      <div class="absolute top-1/2 -translate-y-1/2 left-0 right-0 h-1.5 bg-gray-100 rounded-full"></div>
      <!-- Active range -->
      <div
        class="absolute top-1/2 -translate-y-1/2 h-1.5 bg-gray-900 rounded-full"
        :style="rangeStyle"
      />
      <!-- Min thumb -->
      <input
        type="range"
        :min="HARDCODED_MIN"
        :max="HARDCODED_MAX"
        v-model.number="localMin"
        @input="onMinInput"
        @pointerup="commit"
        @keyup.enter="commit"
        aria-label="Minimum price slider"
        class="range-thumb"
      />
      <!-- Max thumb -->
      <input
        type="range"
        :min="HARDCODED_MIN"
        :max="HARDCODED_MAX"
        v-model.number="localMax"
        @input="onMaxInput"
        @pointerup="commit"
        @keyup.enter="commit"
        aria-label="Maximum price slider"
        class="range-thumb"
      />
    </div>

    <!-- Min/max labels -->
    <div class="flex justify-between mt-2">
      <span class="text-sm text-gray-600 tabular-nums">€{{ HARDCODED_MIN }}</span>
      <span class="text-sm text-gray-600 tabular-nums">€{{ HARDCODED_MAX }}</span>
    </div>

  </fieldset>
</template>

<script setup lang="ts">
import { ref, watch, computed } from "vue";
import { useCatalogStore } from "../stores/catalog";

const catalog = useCatalogStore();
const emit = defineEmits<{
  (e: "change", range: { min: number; max: number }): void
}>();

const HARDCODED_MIN = 0;
const HARDCODED_MAX = 70;

const localMin = ref(HARDCODED_MIN);
const localMax = ref(HARDCODED_MAX);
const minInput = ref(String(HARDCODED_MIN));
const maxInput = ref(String(HARDCODED_MAX));

const rangeStyle = computed(() => {
  const minPct = ((localMin.value - HARDCODED_MIN) / (HARDCODED_MAX - HARDCODED_MIN)) * 100;
  const maxPct = ((localMax.value - HARDCODED_MIN) / (HARDCODED_MAX - HARDCODED_MIN)) * 100;
  return { left: `${minPct}%`, right: `${100 - maxPct}%` };
});

function onMinInput() {
  if (localMin.value >= localMax.value) localMin.value = localMax.value - 1;
  minInput.value = String(localMin.value);
}

function onMaxInput() {
  if (localMax.value <= localMin.value) localMax.value = localMin.value + 1;
  maxInput.value = String(localMax.value);
}

function commitFromInputs() {
  const parsedMin = Number(minInput.value.trim());
  const parsedMax = Number(maxInput.value.trim());

  if (Number.isNaN(parsedMin) || Number.isNaN(parsedMax)) {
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
  emit("change", { min: localMin.value, max: localMax.value });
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
  width: 18px;
  height: 18px;
  background-color: #111827; /* gray-900 */
  border-radius: 9999px;
  cursor: pointer;
  border: 2px solid white;
  box-shadow: 0 1px 3px rgba(0,0,0,0.2);
  transition: transform 0.15s, box-shadow 0.15s;
}

.range-thumb::-webkit-slider-thumb:hover {
  transform: scale(1.2);
  box-shadow: 0 2px 6px rgba(0,0,0,0.25);
}

.range-thumb::-moz-range-thumb {
  pointer-events: auto;
  width: 18px;
  height: 18px;
  border-radius: 9999px;
  background-color: #111827;
  cursor: pointer;
  border: 2px solid white;
  box-shadow: 0 1px 3px rgba(0,0,0,0.2);
}
</style>