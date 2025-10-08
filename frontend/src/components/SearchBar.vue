<template>
  <div class="searchbar">
    <input
      v-model="q"
      @input="onInput"
      @keydown.enter.prevent="submit"
      placeholder="Search books, authors, brands..."
      aria-label="Search books"
    />
    <button @click="submit">Search</button>

    <ul v-if="suggestions.length && open" class="suggestions">
      <li v-for="s in suggestions" :key="s" @click="choose(s)">{{ s }}</li>
    </ul>
  </div>
</template>

<script setup lang="ts">
import { ref, watch, onMounted, onBeforeUnmount, computed } from "vue";
import { useCatalogStore } from "../stores/catalog";

const emit = defineEmits<{
  (e: "search", q: string): void
}>();

const q = ref("");
const open = ref(false);
const catalog = useCatalogStore();
const suggestions = computed(() => catalog.suggestions);

let timer: number | null = null;
const DEBOUNCE_MS = 250;

function onInput() {
  open.value = !!q.value.trim();
  if (timer) window.clearTimeout(timer);
  timer = window.setTimeout(() => {
    if (q.value.trim()) {
      catalog.loadSuggestions(q.value.trim());
    } else {
      catalog.suggestions = [];
    }
  }, DEBOUNCE_MS);
}

function submit() {
  emit("search", q.value.trim());
  open.value = false;
}

function choose(s: string) {
  q.value = s;
  emit("search", s);
  open.value = false;
}

// watch catalog filters to reset search input
watch(
  () => catalog.filters.search,
  (newVal) => {
    if (!newVal) {
      q.value = "";
      open.value = false;
    }
  }
);


onBeforeUnmount(() => {
  if (timer) window.clearTimeout(timer);
});
</script>

<style scoped>
.searchbar { position:relative; display:flex; gap:8px; align-items:center; }
.suggestions { position:absolute; top:100%; left:0; right:0; background:#fff; border:1px solid #ddd; max-height:240px; overflow:auto; z-index:10; list-style:none; margin:6px 0 0; padding:0; }
.suggestions li { padding:8px; cursor:pointer; }
.suggestions li:hover { background:#f5f5f5; }
</style>
