<template>
  <aside class="facets">
    <section v-if="facets">
      <h4>Categories</h4>
      <ul>
        <li v-for="c in facets.categories" :key="c.category__id">
          <button
            :class="{ active: selectedCategory === c.category__name }"
            @click="toggleCategory(c.category__name)"
          >
            {{ c.category__name }} ({{ c.count }})
          </button>
        </li>
      </ul>
    </section>

    <section v-if="facets">
      <h4>Brands</h4>
      <ul>
        <li v-for="b in facets.brands" :key="b.brand__id">
          <button
            :class="{ active: selectedBrand === b.brand__name }"
            @click="toggleBrand(b.brand__name)"
          >
            {{ b.brand__name }} ({{ b.count }})
          </button>
        </li>
      </ul>
    </section>

    <button v-if="hasAnyFilter" @click="clearAll">Clear filters</button>
  </aside>
</template>

<script setup lang="ts">
import { computed } from "vue";
import { useCatalogStore } from "../stores/catalog";


const catalog = useCatalogStore();


const facets = computed(() => catalog.facets);
const selectedCategory = computed(() => catalog.filters?.category ?? null);
const selectedBrand = computed(() => catalog.filters?.brand ?? null);
const hasAnyFilter = computed(() => Object.keys(catalog.filters || {}).length > 0);

function toggleCategory(name: string) {
  catalog.setFilter("category", selectedCategory.value === name ? "" : name);
  catalog.loadBooks();
  catalog.loadFacets();
}

function toggleBrand(name: string) {
  catalog.setFilter("brand", selectedBrand.value === name ? "" : name);
  catalog.loadBooks();
  catalog.loadFacets();
}

function clearAll() {
  catalog.clearFilters();
  catalog.loadBooks();
  catalog.loadFacets();

}
</script>

<style scoped>
.facets { padding:12px; border-right:1px solid #eee; width:230px; }
button.active { font-weight:700; }
</style>
