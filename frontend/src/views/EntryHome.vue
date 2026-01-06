<template>
  <div class="max-w-7xl mx-auto px-4 py-8">
    <!-- Hero -->
    <!-- <section
      class="mb-12 rounded-xl bg-gradient-to-r from-indigo-600 to-purple-600 text-white p-8"
    >
      <h1 class="text-4xl font-bold mb-3">
        Discover your next favorite book
      </h1>
      <p class="text-lg opacity-90 mb-6">
        Browse new arrivals, best sellers, and top rated books.
      </p>

      <RouterLink
        to="/book"
        class="inline-block bg-white text-indigo-600 font-semibold px-6 py-3 rounded-lg shadow hover:bg-gray-100 transition"
      >
        Browse catalog
      </RouterLink>
    </section> -->

    <!-- New Arrivals -->
    <BookCarousel
      title="New Arrivals"
      :books="newArrivals"
      link="/book?ordering=-created_at"
    />

    <!-- Best Sellers -->
    <BookCarousel
      title="Best Sellers"
      :books="bestSellers"
      link="/book?ordering=-sold_count"
    />

    <!-- Top Rated -->
    <BookCarousel
      title="Top Rated"
      :books="topRated"
      link="/book?ordering=relevance"
    />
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
