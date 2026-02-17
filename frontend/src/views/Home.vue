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
import CatalogGrid from "../components/CatalogGrid.vue";
import Facets from "../components/Facets.vue";
import BookDetails from "../components/BookDetails.vue";
import { useRoute, useRouter } from "vue-router";
import EntryHome from "./EntryHome.vue";
import { useHead } from '@vueuse/head'
import { ref } from "vue"

const selectedCategory = computed(() => catalog.filters?.category ?? null);

const route = useRoute();
const router = useRouter();
const facetsOpen = ref(false)

const catalog = useCatalogStore();
const isFilterActive = computed(() => {
  return Object.values(catalog.filters).some(value => 
    value !== null && value !== undefined && value !== ''
  );
});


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


onMounted(async () => {
  catalog.filters = { ...route.query };
  await catalog.loadFacets();
  await catalog.loadBooks();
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
