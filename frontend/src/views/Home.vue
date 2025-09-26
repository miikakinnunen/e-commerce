<template>
  <div class="home">
    <SearchBar @search="onSearch" />

    <div class="main">
      <Facets />
      <div class="content">
        <div class="controls">
          <!-- add sorting / pagination controls here -->
        </div>

        <CatalogGrid :items="books" :loading="loading" :total="total" />
      </div>
      <div class="login-bar">
        <LoginBar />
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { onMounted, watch, computed } from "vue";
import { useCatalogStore } from "../stores/catalog";
import SearchBar from "../components/SearchBar.vue";
import CatalogGrid from "../components/CatalogGrid.vue";
import Facets from "../components/Facets.vue";
import LoginBar from "../components/LoginBar.vue"

const catalog = useCatalogStore();

const DEBOUNCE_MS = 300;
let booksTimer: number | null = null;
let facetsTimer: number | null = null;

function scheduleLoad() {
  if (booksTimer) clearTimeout(booksTimer);
  booksTimer = window.setTimeout(async () => {
    await catalog.loadBooks(catalog.filters);
  }, DEBOUNCE_MS);
}

function scheduleFacetLoad() {
  if (facetsTimer) clearTimeout(facetsTimer);
  facetsTimer = window.setTimeout(async () => {
    await catalog.loadFacets(catalog.filters);
  }, 150);
}

async function onSearch(q: string) {
  catalog.setSearch(q);
  scheduleLoad();
  scheduleFacetLoad();
}

onMounted(async () => {
  // initial load
  await catalog.loadFacets();
  await catalog.loadBooks();
});

// react to filter changes (if other components change filters directly)
watch(
  () => catalog.filters,
  () => {
    scheduleLoad();
    scheduleFacetLoad();
  },
  { deep: true }
);

const books = computed(() => catalog.books);
const loading = computed(() => catalog.loading);
const total = computed(() => catalog.total);
</script>

<style scoped>
.main { display:flex; gap:16px; margin-top:12px; }
.content { flex:1; padding:8px; }
.controls { margin-bottom:12px; display:flex; justify-content:flex-end; }
</style>
