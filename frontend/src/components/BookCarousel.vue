<template>
  <section class="mb-16" :aria-label="title">
    <div class="flex items-center justify-between mb-6">
      <h2 class="text-2xl sm:text-3xl font-bold text-gray-800 tracking-tight">
        {{ title }}
      </h2>

    </div>

    <div class="grid gap-6 grid-cols-1 sm:grid-cols-2 lg:grid-cols-4">
      <article
        v-for="book in books"
        :key="book.id"
        class="group relative flex flex-col border border-gray-100 rounded-2xl bg-white shadow-sm hover:shadow-xl transition-all duration-300"
      >
        <RouterLink :to="`/book/${book.id}`" class="flex-1 flex flex-col border border-gray-200 rounded-lg">
          <div class="bg-gray-50 overflow-hidden rounded-t-2xl h-64 flex items-center justify-center p-4">
            <img
              v-if="book.images?.thumbnail || book.image_url"
              :src="book.images?.thumbnail || book.image_url"
              :alt="`Cover of ${book.title}`"
              loading="lazy"
              class="max-h-full max-w-full object-contain rounded shadow-sm group-hover:scale-105 transition-transform duration-500"
            />
            <img
              v-else
              :src="notAvailableImage"
              alt="Cover image not available"
              class="max-h-full max-w-full object-contain rounded shadow-sm group-hover:scale-105 transition-transform duration-500 opacity-60"
            />
          </div>

          <div class="p-4 flex-1 flex flex-col">
            <h3 class="font-bold text-gray-800 text-lg line-clamp-1 mb-1 group-hover:text-indigo-600 transition-colors">
              {{ book.title }}
            </h3>

            <p class="text-sm text-gray-500 mb-4 line-clamp-1">
              by {{ authorNames(book) }}
            </p>

            <div class="mt-auto flex items-center justify-between">
              <span class="text-lg font-black text-gray-700">
                €{{ book.price }}
              </span>

              <div class="flex items-center bg-yellow-50 px-2 py-1 rounded-lg text-wrap" :aria-label="`Rating: ${book.avg_rating} out of 5 stars`">
                <span class="text-yellow-500 mr-1" aria-hidden="true">★</span>
                <span class="text-sm font-bold text-yellow-700">{{ book.avg_rating }}</span>
              </div>
            </div>
          </div>
        </RouterLink>
      </article>
    </div>
  </section>
</template>

<style scoped>
/* Ensures text doesn't break layout on mobile */
.line-clamp-1 {
  display: -webkit-box;
  -webkit-line-clamp: 1;
  -webkit-box-orient: vertical;  
  overflow: hidden;
}
</style>

<script setup lang="ts">
import type { PropType } from "vue";
import notAvailableImage from "../assets/not-available.png";

defineProps({
  title: { type: String, required: true },
  books: { type: Array as PropType<any[]>, required: true },
  //link: { type: String, default: null },
});

function authorNames(book: any) {
  return book.authors?.map((a: any) => a.name).join(", ");
}
</script>
