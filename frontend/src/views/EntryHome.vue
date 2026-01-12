<template>
  <div class="max-w-7xl mx-auto px-4 py-6 sm:py-10">
    
    <section 
      class="mb-12 rounded-2xl bg-gradient-to-r from-indigo-700 to-purple-700 text-white p-6 sm:p-10 shadow-lg"
      aria-labelledby="hero-title"
    >
      <h1 id="hero-title" class="text-3xl sm:text-4xl lg:text-5xl font-extrabold mb-4 leading-tight">
        Discover your next favorite book
      </h1>
      <p class="text-base sm:text-lg opacity-90 mb-8 max-w-2xl">
        Explore our curated selection of new arrivals, best sellers, and top-rated books from authors around the world.
      </p>

    </section>

    <div class="space-y-4">
      <BookCarousel
        title="New Arrivals"
        :books="newArrivals"
        class="text-gray-200"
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
import { RouterLink } from "vue-router";
import BookCarousel from "../components/BookCarousel.vue";
import {
  getNewArrivals,
  getBestSellers,
  getTopRated,
} from "../services/catalog";

const newArrivals = ref<any[]>([]);
const bestSellers = ref<any[]>([]);
const topRated = ref<any[]>([]);

onMounted(async () => {
  const [na, bs, tr] = await Promise.all([
    getNewArrivals(),
    getBestSellers(),
    getTopRated(),
  ]);

  newArrivals.value = na.data;
  bestSellers.value = bs.data;
  topRated.value = tr.data;
  console.log("RETY DATA: ", bs.data)
});
</script>
