<template>
  <div>
    <div v-if="loading" class="loading">Loading…</div>
    <div v-else-if="items.length === 0" class="empty">No results</div>
    <div v-else class="grid">
      <BookCard v-for="b in items" :key="b.id" :book="b" />
    </div>
  </div>
</template>

<script setup lang="ts">
import BookCard from "./BookCard.vue";
import type { Book } from "../services/catalog";
defineProps<{ items: Book[]; loading?: boolean }>();
</script>

<style scoped>
.grid { display:grid; grid-template-columns: repeat(auto-fill,minmax(200px,1fr)); gap:12px; }
.loading, .empty { padding:20px; text-align:center; color:#666; }
</style>
