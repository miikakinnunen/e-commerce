<template>
  <form
    class="relative flex items-center gap-2"
    role="search"
    @submit.prevent="submit"
  >
    <!-- Input -->
    <input
      v-model="q"
      @input="onInput"
      @keydown.enter.prevent="submit"
      placeholder="Search books, authors, brands…"
      aria-label="Search books"
      :aria-expanded="open"
      aria-controls="search-suggestions"
      class="flex-1 p-2 border rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
      ref="searchWrapper"
    />

    <!-- Search button -->
    <button
      type="submit"
      class="px-4 py-2 text-md font-semibold bg-white/25 text-white border border-white/20 rounded-xl hover:bg-white/35 focus:outline-none focus:ring-2 focus:ring-white/50 transition-colors"
    >
      Search
    </button>

    <!-- Suggestions dropdown -->
    <ul
      v-if="suggestions.length && open"
      id="search-suggestions"
      role="listbox"
      class="absolute top-full left-0 right-0 mt-1 bg-white border border-gray-300 rounded shadow max-h-60 overflow-auto z-10"
    >
      <li
        v-for="s in suggestions"
        :key="s"
        role="option"
        tabindex="0"
        @click="choose(s)"
        @keydown.enter.prevent="choose(s)"
        class="px-3 py-2 cursor-pointer hover:bg-gray-100 focus:bg-gray-200"
      >
        {{ s }}
      </li>
    </ul>
  </form>
</template>


<script setup lang="ts">
import { ref, watch, onBeforeUnmount, computed } from "vue";
import { useCatalogStore } from "../stores/catalog";
import { onClickOutside } from "@vueuse/core";


const emit = defineEmits<{
  (e: "search", q: string): void
}>();

const q = ref("");
const open = ref(false);
const catalog = useCatalogStore();
const suggestions = computed(() => catalog.suggestions);
const searchWrapper = ref(null);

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

onClickOutside(searchWrapper, () => {
  open.value = false;
});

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
