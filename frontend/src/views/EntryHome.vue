<!--EntryHome-->
<template>
  <div class="max-w-7xl mx-auto px-4 py-8 sm:py-14">

    <section
      class="mb-14 rounded-3xl bg-gray-950 text-white p-8 sm:p-14 relative overflow-hidden"
      aria-labelledby="hero-title"
    >
      <!-- Subtle background texture -->
      <div class="absolute inset-0 opacity-10 pointer-events-none"
        style="background-image: radial-gradient(circle at 20% 50%, #a78bfa 0%, transparent 50%), radial-gradient(circle at 80% 20%, #f472b6 0%, transparent 40%);"
      />
      <div class="relative z-10 max-w-2xl">
        <p class="text-xs font-semibold tracking-widest text-gray-200 uppercase mb-4">Curated for you</p>
        <h1 id="hero-title" class="text-4xl sm:text-5xl lg:text-6xl font-extrabold mb-5 leading-tight tracking-tight">
          Discover your next<br/>
          <span class="text-violet-400">favorite book.</span>
        </h1>
        <p class="text-base sm:text-lg text-yellow-900 mb-10 leading-relaxed">
          Explore our curated selection of new arrivals, best sellers, and top-rated books from authors around the world.
        </p>
        <button
          class="inline-flex items-center gap-2 text-sm font-semibold bg-white text-gray-900 rounded-xl px-6 py-3 hover:bg-gray-100 transition-colors shadow-sm"
          @click="browseAll()"
        >
          Browse All
          <span aria-hidden="true">→</span>
        </button>
      </div>
    </section>

    <div class="space-y-12">
      <BookCarousel title="New Arrivals" :books="newArrivals" />
      <BookCarousel title="Best Sellers" :books="bestSellers" />
      <BookCarousel title="Top Rated" :books="topRated" />
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from "vue";
import { useCatalogStore } from "../stores/catalog";
import { useCartStore } from "../stores/cart";
import BookCarousel from "../components/BookCarousel.vue";
import { loadFeaturedBooks } from "../services/catalog";

const newArrivals = ref<any[]>([]);
const bestSellers = ref<any[]>([]);
const topRated = ref<any[]>([]);
const catalogStore = useCatalogStore();
const cartStore = useCartStore();

onMounted(async () => {
  const res = await loadFeaturedBooks();
  const data = res.data;
  await cartStore.loadCart();
  newArrivals.value = data.new_arrivals;
  bestSellers.value = data.best_sellers;
  topRated.value = data.top_rated;
});

function browseAll() {
  catalogStore.loadBooks();
  catalogStore.filters = { ...catalogStore.filters, page: 1 };
}
</script>