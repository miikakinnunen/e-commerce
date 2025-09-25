<template>
  <article class="book-card">
    
    <div class="meta">
      <h3 class="title">{{ book.title }}</h3>
      <p class="authors">{{ authorsText }}</p>
      <p class="price">€{{ book.price }}</p>
      <p class="stock" v-if="book.stock_quantity <= 0">Out of stock</p>
      <img v-if="book.image_url" :src="book.image_url" :alt="'no available image'" class="cover" />
    </div>
  </article>
</template>

<script setup lang="ts">
import { computed } from "vue";
import type { Book } from "../services/catalog";

const props = defineProps<{ book: Book }>();

const authorsText = computed(() => props.book.authors.map(a => a.name).join(", "));
</script>

<style scoped>
.book-card { display:flex; gap:12px; padding:12px; border:1px solid #eee; border-radius:6px; }
.cover { width:96px; height:140px; object-fit:cover; }
.meta { flex:1; }
.title { margin:0 0 6px 0; font-size:1.05rem; }
</style>
