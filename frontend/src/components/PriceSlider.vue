<template>
  <div class="price-slider">
  <label>Price Range</label>
  <div class="inputs">
    <input type="number" @input="emitChange" v-model.number="localMin" :min="0" :max="35" />
    <span>–</span>
    <input type="number" @input="emitChange" v-model.number="localMax" :min="35" :max="70" />
  </div>

  <input
    type="range"
    :min="0"
    :max="35"
    v-model.number="localMin"
    @change="emitChange"
  />
  <input
    type="range"
    :min="35"
    :max="70"
    v-model.number="localMax"
    @change="emitChange"
  />
</div>
</template>

<script setup lang="ts">
import { ref, watch } from "vue";
import { useCatalogStore } from "../stores/catalog";

// const props = defineProps<{
//   min: number;
//   max: number;
// }>();
const catalog = useCatalogStore();

const emit = defineEmits<{
  (e: "change", range: { min: number; max: number }): void
}>();

const HARDCODED_MIN = 0;
const HARDCODED_MAX = 70;

const localMin = ref(HARDCODED_MIN);
const localMax = ref(HARDCODED_MAX);

// const localMin = ref(props.min);
// const localMax = ref(props.max);

function emitChange() {
  if (localMin.value <= localMax.value) {
    emit("change", { min: localMin.value, max: localMax.value });
  }
}

watch(
  () => [catalog.facets?.price_min, catalog.facets?.price_max],
  ([newMin, newMax]) => {
    if (newMin !== undefined && newMin !== null) {
      localMin.value = newMin;
    }
    if (newMax !== undefined && newMax !== null) {
      localMax.value = newMax;
    }
  }
);

// keep local values in sync if facets update
// watch(() => [props.min, props.max], ([newMin, newMax]) => {
//   localMin.value = newMin;
//   localMax.value = newMax;
// });
</script>

<style scoped>
.price-slider { margin: 16px 0; }
.inputs { display:flex; gap:8px; margin-bottom:8px; }
input[type=number] { width:70px; }
</style>
