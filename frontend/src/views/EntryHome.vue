<!--EntryHome-->
<template>
  <div class="max-w-7xl mx-auto px-4 py-6 sm:py-10">
    
    <section 
      class="mb-12 opacity-85 rounded-2xl bg-gradient-to-br from-indigo-700 via-purple-700 to-fuchsia-700 text-white p-6 sm:p-10 shadow-lg"
      aria-labelledby="hero-title"
    >
      <h1 id="hero-title" class="text-3xl sm:text-4xl lg:text-5xl font-extrabold mb-6 leading-tight">
        Discover your next favorite book
      </h1>
      <p class="text-base sm:text-lg opacity-90 mb-8 max-w-2xl">
        Explore our curated selection of new arrivals, best sellers, and top-rated books from authors around the world.
      </p>
      <button class="text-lg font-semibold bg-white text-purple-700
         rounded-lg px-6 py-3
         hover:bg-purple-50 transition shadow-md"
      @click="browseAll()">
        Browse All
      </button>
    </section>

    <div class="space-y-10">
      <BookCarousel
        title="New Arrivals"
        :books="newArrivals"
      />

      <BookCarousel
        title="Best Sellers"
        :books="bestSellers"
      />

      <BookCarousel
        title="Top Rated"
        :books="topRated"
      />
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from "vue";
import { useCatalogStore } from "../stores/catalog";
import { useRouter } from "vue-router";
import BookCarousel from "../components/BookCarousel.vue";
import {
  loadFeaturedBooks,
} from "../services/catalog";

const newArrivals = ref<any[]>([]);
const bestSellers = ref<any[]>([]);
const topRated = ref<any[]>([]);
const catalogStore = useCatalogStore();
const route = useRouter();

onMounted(async () => {
  // const [na, bs, tr] = await Promise.all([
  //   getNewArrivals(),
  //   getBestSellers(),
  //   getTopRated(),
  // ]);
  const res = await loadFeaturedBooks()
  const data = res.data
  console.log("FEATURED RESPONSE: ", data)

  newArrivals.value = data.new_arrivals;
  bestSellers.value = data.best_sellers;
  topRated.value = data.top_rated;
});

function browseAll() {
  catalogStore.loadBooks();
  catalogStore.filters = { ...catalogStore.filters, page: 1    
  }
}
</script>
