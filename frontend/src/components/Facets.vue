<template>
  <aside class="facets">
    <PriceSlider
      v-if="facets"
      :min="Number(facets.price_min)"
      :max="Number(facets.price_max)"
      @change="updatePriceRange"
    />
    <OrderButton/>
    <button v-if="hasAnyFilter" @click="clearAll">Clear filters</button>
    <!-- categories -->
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

    <!-- brands -->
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

    
  </aside>
</template>

<script setup lang="ts">
import { computed } from "vue";
import { useCatalogStore } from "../stores/catalog";
import PriceSlider from "./PriceSlider.vue";
import OrderButton from "./OrderButton.vue";

const catalog = useCatalogStore();

const facets = computed(() => catalog.facets);
const selectedCategory = computed(() => catalog.filters?.category ?? null);
const selectedBrand = computed(() => catalog.filters?.brand ?? null);
const hasAnyFilter = computed(() => Object.keys(catalog.filters || {}).length > 0);

function toggleCategory(name: string) {
  catalog.setFilter("category", selectedCategory.value === name ? "" : name);
  // catalog.loadBooks();
  // catalog.loadFacets();
}

function toggleBrand(name: string) {
  catalog.setFilter("brand", selectedBrand.value === name ? "" : name);
  // catalog.loadBooks();
  // catalog.loadFacets();
}

function updatePriceRange(range: { min: number; max: number }) {
  catalog.setPriceRange(range.min, range.max);
  // catalog.loadBooks();
  // catalog.loadFacets();
}

function clearAll() {
  catalog.clearFilters();
  // catalog.loadBooks();
  // catalog.loadFacets();
}
</script>
