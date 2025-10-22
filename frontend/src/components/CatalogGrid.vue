<template>
  <div>
    <!-- Loading / Empty States -->
    <div v-if="loading" class="py-5 text-center text-gray-500">Loading…</div>
    <div v-else-if="items.length === 0" class="py-5 text-center text-gray-500">No results</div>

    <!-- Grid of Books -->
    <div v-else class="grid gap-3 grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4">
      <BookCard v-for="b in items" :key="b.id" :book="b" />
    </div>

    <!-- Status -->
    <div class="mt-4 text-gray-600 text-sm">
      Showing {{ items.length }} of {{ total }}
    </div>

    <!-- Pagination -->
    <div v-if="catalog.isPaginated" class="mt-4 flex justify-center">
      <button
        @click="catalog.loadMore"
        :disabled="!catalog.next"
        class="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
      >
        Load more
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import BookCard from "./BookCard.vue";
import type { Book } from "../services/catalog";
import { useCatalogStore } from "../stores/catalog";

const catalog = useCatalogStore();

defineProps<{ items: Book[]; loading?: boolean; total?: number }>();
</script>
