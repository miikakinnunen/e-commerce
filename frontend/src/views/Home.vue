<template>
  <div class="home">
    <SearchBar @search="onSearch" v-if="!route.params.id"/>

    <div class="main">
      <Facets 
      v-if="!route.params.id"/>
      <div class="content">
        <div class="controls" v-if="!route.params.id">
          <!-- sorting / pagination controls -->
        </div>

        <CatalogGrid
          v-if="!route.params.id"
          :items="books"
          :loading="loading"
          :total="total"
        />

        <BookDetails v-else />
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
import BookDetails from "../components/BookDetails.vue";
import { useCartStore } from "../stores/cart";

import { useRoute, useRouter } from "vue-router";

const route = useRoute();
const router = useRouter();



const catalog = useCatalogStore();
const store = useCartStore();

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
  // scheduleLoad();
  // scheduleFacetLoad();
}

onMounted(async () => {
  // url method
  catalog.filters = { ...route.query };

  // initial load
  await catalog.loadFacets();
  await catalog.loadBooks();
  await store.loadCart();
});

// react to filter changes (if other components change filters directly)
// watch(
//   () => catalog.filters,
//   () => {
//     scheduleLoad();
//     scheduleFacetLoad();
//   },
//   { deep: true }
// );

watch( //Watch 1
  () => catalog.filters,
  (filters) => {
    router.push({
      query: { ...filters },
    });
  },
  { deep: true }
);

watch( //Watch 2
  () => route.query,
  (q) => {
    catalog.filters = { ...q };
    catalog.loadBooks();
    catalog.loadFacets();
  }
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
