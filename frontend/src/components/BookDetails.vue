<template>
  <!-- Loading -->
  <div
    v-if="loading"
    class="flex flex-col items-center justify-center min-h-[70vh] w-full gap-4 text-gray-500"
  >
    <svg class="w-7 h-7 animate-spin" fill="none" viewBox="0 0 24 24">
      <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"/>
      <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8z"/>
    </svg>
    <p class="text-sm">Fetching book details…</p>
  </div>

  <!-- Book -->
  <main v-else-if="book" class="max-w-5xl mx-auto px-4 py-10">

    <!-- Back -->
    <button
      @click="goBack"
      aria-label="Go back to book list"
      class="mb-6 px-3 py-1.5 rounded-lg bg-gray-100 border border-gray-300 text-sm hover:bg-gray-200 transition"
    >
      ← Back
    </button>

    <article class="bg-white border border-gray-100 rounded-3xl shadow-sm overflow-hidden">
      <div class="grid md:grid-cols-[260px_1fr]">

        <!-- Cover panel -->
        <div class="bg-gray-50 border-r border-gray-100 flex items-start justify-center p-8 pt-10">
          <img
            :src="book.images?.large || book.image_url || notAvailableImage"
            @error="(e) => (e.target as HTMLImageElement).src = notAvailableImage"
            :alt="book.title || 'Book cover'"
            class="w-full max-w-[200px] rounded-xl shadow-lg object-cover"
          />
        </div>

        <!-- Info panel -->
        <section class="p-8 flex flex-col gap-5">

          <header class="space-y-2">
            <h1 class="text-3xl font-bold text-gray-900 leading-tight tracking-tight">
              {{ book.title }}
            </h1>
            <div class="flex items-center gap-2">
              <StarRatingComponent :avg_rating="book.avg_rating" />
              <span class="text-sm text-gray-500 tabular-nums">{{ book.avg_rating.toFixed(1) }} / 5</span>
            </div>
          </header>

          <!-- Authors & Publisher -->
          <div class="space-y-1 text-sm">
            <p class="text-gray-500">
              <span class="font-medium text-gray-700">Authors</span>
              <span class="mx-2 text-gray-200">|</span>
              {{ authorsText || "Unknown author" }}
            </p>
            <p class="text-gray-500">
              <span class="font-medium text-gray-700">Publisher</span>
              <span class="mx-2 text-gray-200">|</span>
              {{ book.brand?.name || "No publisher" }}
            </p>
          </div>

          <!-- Description -->
          <div class="border-t border-gray-100 pt-5">
            <h2 class="text-xs font-semibold tracking-widest text-gray-500 uppercase mb-2">Description</h2>
            <p class="text-gray-600 leading-relaxed text-sm">
              {{ book.description || "No description available." }}
            </p>
          </div>

          <!-- Price, stock, CTA -->
          <div class="border-t border-gray-100 pt-5 flex flex-wrap items-center gap-4">
            <span class="text-3xl font-bold text-gray-900">{{ book.price }} €</span>
            <span
              :class="[
                'text-sm font-semibold px-2.5 py-1 rounded-full',
                book.stock_quantity > 5
                  ? 'bg-emerald-100 text-emerald-800'
                  : 'bg-red-100 text-red-700'
              ]"
              aria-live="polite"
            >
              {{ book.stock_quantity > 0 ? `${book.stock_quantity} in stock` : 'Out of stock' }}
            </span>
          </div>

          <div v-if="book.stock_quantity > 0">
            <AddToCartButton :book-id="book.id" :quantity="1" />
          </div>

          <!-- Specs -->
          <div class="border-t border-gray-100 pt-4">
            <h2 class="text-xs font-semibold tracking-widest text-gray-500 uppercase mb-3">Specifications</h2>
            <dl class="grid grid-cols-2 gap-x-6 gap-y-2 text-sm">
              <div>
                <dt class="text-gray-500">Weight</dt>
                <dd class="text-gray-700 font-medium">{{ book.weight_g }}g / {{ book.weight_oz }}oz</dd>
              </div>
              <div>
                <dt class="text-gray-500">Size (cm)</dt>
                <dd class="text-gray-700 font-medium">{{ book.height_cm }} × {{ book.width_cm }} × {{ book.depth_cm }}</dd>
              </div>
              <div>
                <dt class="text-gray-500">Size (in)</dt>
                <dd class="text-gray-700 font-medium">{{ book.dimensions_in }}</dd>
              </div>
            </dl>
          </div>
        </section>
      </div>
    </article>

    <!-- Cart error -->
    <div
      v-if="cartStore.error"
      role="alert"
      class="mt-4 px-4 py-3 bg-red-50 border border-red-100 text-red-500 text-sm rounded-xl text-center"
    >
      {{ cartStore.error }}
    </div>

    <!-- Reviews -->
    <div class="mt-6">
      <ReviewComponent :book-id="book.id" />
    </div>
  </main>

  <!-- Not found -->
  <div v-else class="flex flex-col items-center justify-center min-h-[50vh] gap-3 text-gray-500">
    <svg class="w-12 h-12 text-gray-200" fill="none" stroke="currentColor" stroke-width="1.5" viewBox="0 0 24 24">
      <path stroke-linecap="round" stroke-linejoin="round" d="M12 6.042A8.967 8.967 0 006 3.75c-1.052 0-2.062.18-3 .512v14.25A8.987 8.987 0 016 18c2.305 0 4.408.867 6 2.292m0-14.25a8.966 8.966 0 016-2.292c1.052 0 2.062.18 3 .512v14.25A8.987 8.987 0 0018 18a8.967 8.967 0 00-6 2.292m0-14.25v14.25" />
    </svg>
    <p class="text-sm font-medium">Book not found.</p>
    <button
      @click="router.push('/')"
      class="text-sm text-violet-500 hover:text-violet-700 transition-colors"
    >
      Back to Home
    </button>
  </div>
</template>

<script setup lang="ts">
import { useHead } from "@vueuse/head";
import { computed, onMounted, ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import { useCatalogStore } from "../stores/catalog";
import notAvailableImage from "../assets/not-available.png";
import AddToCartButton from "./cart/AddToCartButton.vue";
import { useCartStore } from "../stores/cart";
import ReviewComponent from "./ReviewComponent.vue";
import StarRatingComponent from "./StarRatingComponent.vue";

const loading = ref(true);
const route = useRoute();
const router = useRouter();
const catalog = useCatalogStore();
const cartStore = useCartStore();
const book = computed(() => catalog.currentBook);

const authorsText = computed(() =>
  book.value ? book.value.authors.map((a) => a.name).join(", ") : ""
);

onMounted(async () => {
  loading.value = true;
  cartStore.error = "";
  catalog.currentBook = null;

  try {
    await catalog.loadCurrentBook(Number(route.params.id));
  } finally {
    loading.value = false;
  }
});

useHead(() => {
  if (!book.value) return { title: `Loading book… | Niinuli's book shop` };
  return {
    title: `${book.value.title} | Niinuli's book shop`,
    meta: [
      {
        name: "description",
        content: book.value.description?.slice(0, 155) || `Buy ${book.value.title} online.`
      }
    ],
    link: [{ rel: "canonical", href: `https://localhost:5173/book/${route.params.id}` }]
  };
});

function goBack() {
  cartStore.error = null;
  router.back();
}
</script>