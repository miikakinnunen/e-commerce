<template>

  <div 
    v-if="loading" 
    class="flex flex-col items-center justify-center min-h-[70vh] w-full"
  >
    <div class="relative">
      <div class="animate-spin rounded-full h-16 w-16 border-4 border-gray-200"></div>
      <div class="animate-spin rounded-full h-16 w-16 border-t-4 border-blue-600 absolute top-0 left-0"></div>
    </div>
    
    <p class="mt-4 text-xl font-medium text-gray-600 animate-pulse">
      Fetching book details...
    </p>
  </div>

  <main
    v-if="book"
    class="max-w-5xl mx-auto mt-10 p-6 bg-white rounded-xl shadow-md"
  >
    <!-- Back -->
    <button
      @click="goBack"
      aria-label="Go back to book list"
      class="mb-6 px-3 py-1.5 rounded-lg bg-gray-100 border border-gray-300 text-sm hover:bg-gray-200 transition"
    >
      ← Back
    </button>

    <article class="grid md:grid-cols-[280px_1fr] gap-8">
      <!-- Image -->
      <div class="flex justify-center">
        <img
          :src="book.images?.large || book.image_url || notAvailableImage"
          @error="(e) => (e.target as HTMLImageElement).src = notAvailableImage"
          :alt="book.title || 'Book cover'"
          class="w-full max-w-[260px] rounded-lg border border-gray-200 shadow-sm object-cover"
        />
      </div>

      <!-- Info -->
      <section class="flex flex-col gap-3">
        <!-- Title -->
        <header>
          <h1 class="text-3xl font-semibold text-gray-900 leading-tight">
            {{ book.title }}
          </h1>

          <div class="mt-1 flex items-center gap-2">
            <StarRatingComponent :avg_rating="book.avg_rating" />
            <span class="text-sm text-gray-600">
              {{ book.avg_rating.toFixed(1) }} / 5
            </span>
          </div>
        </header>

        <!-- Authors & publisher -->
        <p class="text-gray-700">
          <strong>Authors:</strong> {{ authorsText || "Unknown author" }}
        </p>

        <p class="text-gray-700">
          <strong>Publisher:</strong> {{ book.brand?.name || "No publisher" }}
        </p>

        <!-- Description -->
        <section aria-labelledby="description-heading" class="mt-3">
          <h2 id="description-heading" class="text-lg font-medium text-gray-800">
            Description
          </h2>
          <p class="text-gray-600 mt-1 leading-relaxed">
            {{ book.description || "No description available." }}
          </p>
        </section>

        <!-- Price & stock -->
        <div class="mt-4 space-y-1">
          <p class="text-xl font-semibold text-green-700">
            {{ book.price }} €
          </p>

          <p
            :class="book.stock_quantity > 0 ? 'text-gray-600' : 'text-red-600'"
            aria-live="polite"
          >
            {{ book.stock_quantity > 0
              ? `In stock: ${book.stock_quantity}`
              : "Out of stock" }}
          </p>
        </div>

        <!-- Add to cart -->
        <div v-if="book.stock_quantity > 0" class="mt-3">
          <AddToCartButton :book-id="book.id" :quantity="1" />
        </div>

        <!-- Specs -->
        <section class="mt-4 text-sm text-gray-700 space-y-1">
          <p><strong>Weight:</strong> {{ book.weight_g }} g / {{ book.weight_oz }} oz</p>
          <p>
            <strong>Size (cm):</strong>
            {{ book.height_cm }} × {{ book.width_cm }} × {{ book.depth_cm }}
          </p>
          <p><strong>Size (in):</strong> {{ book.dimensions_in }}</p>
        </section>
      </section>
    </article>

    <!-- Errors -->
    <div
      v-if="cartStore.error"
      role="alert"
      class="mt-6 p-3 bg-red-100 text-red-600 font-medium rounded text-center"
    >
      {{ cartStore.error }}
    </div>

    <!-- Reviews -->
    <ReviewComponent :book-id="book.id" />
  </main>

<div v-else class="text-center mt-12">
    <p class="text-gray-500 text-lg">Book not found.</p>
    <button 
      @click="router.push('/')" 
      class="mt-4 text-blue-600 hover:underline"
    >
      Back to Home
    </button>
  </div>
</template>


<script setup lang="ts">
import { useHead } from "@vueuse/head";
import { computed, onMounted, watch } from "vue";
import { useRoute, useRouter } from "vue-router";
import { useCatalogStore } from "../stores/catalog";
import notAvailableImage from "../assets/not-available.png";
import AddToCartButton from "./cart/AddToCartButton.vue";
import { useCartStore } from "../stores/cart";
import LoginBar from "./LoginBar.vue";
import ReviewComponent from "./ReviewComponent.vue";
import StarRatingComponent from "./StarRatingComponent.vue";
import { ref } from "vue"; 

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

//older implementation
function starRatings(rating: number) {
  if (typeof rating === 'number') {
        const avg = (rating/5 * 100)
        console.log("AVG RATING %: ", avg)
        return `${avg}%`;
    }
    return '0%'; 
}

// const book = computed(() =>
//   catalog.books.find((b) => b.id === Number(route.params.id))
// );

useHead(() => {
  if (!book.value) {
    return {
      title: `Loading book… | Niinuli's book shop`
    }
  }

  return {
    title: `${book.value.title} | Niinuli's book shop`,
    meta: [
      {
        name: 'description',
        content:
          book.value.description?.slice(0, 155) ||
          `Buy ${book.value.title} online.`
      }
    ],
    link: [
      {
        rel: 'canonical',
        href: `https://localhost:5173/book/${route.params.id}`
      }
    ]
  }
})

function goBack() {
  cartStore.error = null
  router.back();
}
</script>
