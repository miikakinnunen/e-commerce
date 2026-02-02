<!--Home-->
<template>
  <main class="home max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-6">
    
    <div class="main bg-gray-100 flex flex-col md:flex-row gap-6 mt-4">
      
      <button
        class="md:hidden mb-4 px-4 py-2 border rounded-lg
         bg-white shadow-sm hover:bg-gray-50 transition"
        @click="facetsOpen = !facetsOpen"
        aria-controls="facets-panel"
        :aria-expanded="facetsOpen"
      >
        {{ facetsOpen ? 'Hide filters' : 'Show filters' }}
      </button>

      <aside
        v-if="!route.params.id"
        id="facets-panel"
        :class="[
          'w-full md:w-64 flex-shrink-0 opacity-90',
          'md:block',
          facetsOpen ? 'block' : 'hidden'
        ]"
      >
        <Facets />
      </aside>



      <div class="content flex-1 p-0 sm:p-4 border rounded-xl bg-white border-gray-300 shadow-xl">
        
        <!-- <div 
          v-if="!route.params.id" 
          class="controls flex justify-end mb-4 min-h-[44px]"
        >
          </div> -->

        <EntryHome v-if="!route.params.id && !isFilterActive"/>

        <section v-else-if="!route.params.id && isFilterActive" aria-labelledby="catalog-title">
          <h1 id="catalog-title" class="text-2xl sm:text-3xl font-bold text-gray-800 p-6 mb-3 justify-center flex">
            {{ selectedCategory ? `${selectedCategory} Books` : 'Book Catalog' }}
          </h1>
          <CatalogGrid
            :items="books"
            :loading="loading"
            :total="total"
          />
        </section>
        
        <BookDetails v-if="route.params.id" />
      </div>

    </div>
  </main>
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
import { ref } from "vue"

//const isBookPage = computed(() => route.params.id)
//const isHomePage = computed(() => !route.params.id && !isFilterActive.value)
//const isListingPage = computed(() => !route.params.id && isFilterActive.value)
const selectedCategory = computed(() => catalog.filters?.category ?? null);

const route = useRoute();
const router = useRouter();
const facetsOpen = ref(false)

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
      title: `${catalog.filters.category} Books | Niinuli's Book Shop`,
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
        content: `Browse our selection of ${catalog.filters.category} books. Discover popular titles, new releases, and great deals at Niinuli's Book Shop.`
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
  //await store.loadCart();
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
