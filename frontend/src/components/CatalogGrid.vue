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
      class="grid gap-3 grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4"
      role="list"
    >
      <li v-for="b in items" :key="b.id">
        <BookCard :book="b" />
      </li>
    </ul>

    <!-- Status -->
    <p
      class="mt-4 text-gray-600 text-sm"
      aria-live="polite"
    >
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
        class="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
        aria-label="Load more books"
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
