<template>
  <div class="home">
    <!-- <SearchBar @search="onSearch" v-if="!route.params.id" /> -->

    <div class="main flex gap-4 mt-3">
      <Facets v-if="!route.params.id" />

      <div class="content flex-1 p-2">
        <div class="controls flex justify-end mb-3" v-if="!route.params.id">
          <!-- sorting / pagination controls -->
        </div>
        <EntryHome v-if="!route.params.id && !isFilterActive"/>
        <CatalogGrid
          v-if="!route.params.id && isFilterActive"
          :items="books"
          :loading="loading"
          :total="total"
        />
        
        <BookDetails v-if="route.params.id" />
      </div>

      <!-- <div class="login-bar">
        <LoginBar />
      </div> -->
    </div>
  </div>
</template>

<script setup lang="ts">
import { onMounted, watch, computed } from "vue";
import { useCatalogStore } from "../stores/catalog";
import SearchBar from "../components/SearchBar.vue";
import CatalogGrid from "../components/CatalogGrid.vue";
import Facets from "../components/Facets.vue";
import LoginBar from "../components/LoginBar.vue";
import BookDetails from "../components/BookDetails.vue";
import { useCartStore } from "../stores/cart";
import { useRoute, useRouter } from "vue-router";
import EntryHome from "./EntryHome.vue";
import { useHead } from '@vueuse/head'

//const isBookPage = computed(() => route.params.id)
//const isHomePage = computed(() => !route.params.id && !isFilterActive.value)
//const isListingPage = computed(() => !route.params.id && isFilterActive.value)
const selectedCategory = computed(() => catalog.filters?.category ?? null);

const route = useRoute();
const router = useRouter();

const catalog = useCatalogStore();
const store = useCartStore();
const isFilterActive = computed(() => {
  // Checks if there are any keys with actual values
  return Object.values(catalog.filters).some(value => 
    value !== null && value !== undefined && value !== ''
  );
});

const DEBOUNCE_MS = 300;
let booksTimer: number | null = null;
let facetsTimer: number | null = null;

useHead(() => {

  if (selectedCategory.value) {
    return {
      title: `${catalog.filters.category} | Niinuli's Book Shop`,
      meta: [
        {
          name: 'description',
          content: `Books listed as ${catalog.filters.category}`
        },
        {
          name: 'robots',
          content: 'noindex,follow'
        }
      ]
    }
  }

  // Home page (default)
  return {
    title: 'Online Bookstore | Buy Books Online',
    meta: [
      {
        name: 'description',
        content: 'Discover bestselling and new books. Fast delivery and great prices.'
      }
    ]
  }
})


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
  catalog.filters = { ...route.query };
  await catalog.loadFacets();
  await catalog.loadBooks();
  await store.loadCart();
});

watch(
  () => route.query,
  async (q) => {
    catalog.filters = { ...q };
    await catalog.loadBooks();
    await catalog.loadFacets();
  }
);

watch(
  () => catalog.filters,
  (filters) => {
    router.replace({ query: { ...filters } });
  },
  { deep: true }
);

const books = computed(() => catalog.books);
const loading = computed(() => catalog.loading);
const total = computed(() => catalog.total);
</script>
