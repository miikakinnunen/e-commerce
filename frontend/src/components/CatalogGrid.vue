<!--CatalogGrid-->
<template>
  <section aria-labelledby="results-heading">
    <h2 id="results-heading" class="sr-only">
      Search results
    </h2>

    <!-- Loading / Empty States -->
    <p
      v-if="loading"
      class="py-5 text-center text-gray-500"
      aria-live="polite"
    >
      Loading results…
    </p>

    <p
      v-else-if="items.length === 0"
      class="py-5 text-center text-gray-500"
      aria-live="polite"
    >
      No results found
    </p>

    <!-- Grid of Books -->
    <ul
      v-else
      class="grid gap-4 grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4"
      role="list"
    >
      <li v-for="b in items" :key="b.id">
        <BookCard :book="b" />
      </li>
    </ul>

    <!-- Status -->
    <p class="mt-6 text-sm text-gray-600 text-center" aria-live="polite">
      Showing {{ items.length }} of {{ total }}
    </p>

    <!-- Pagination -->
    <div
      v-if="catalog.isPaginated"
      class="mt-4 flex justify-center"
    >
      <button
        @click="catalog.loadMore"
        :disabled="!catalog.next"
        class="px-6 py-2 rounded-lg font-semibold
         bg-gray-700 text-white
         hover:bg-gray-900 transition
         disabled:opacity-30 disabled:cursor-not-allowed"
>
        Load more
      </button>
    </div>
  </section>
</template>

<script setup lang="ts">
import BookCard from "./BookCard.vue";
import type { Book } from "../services/catalog";
import { useCatalogStore } from "../stores/catalog";


const catalog = useCatalogStore();

defineProps<{ items: Book[]; loading?: boolean; total?: number }>();
</script>
