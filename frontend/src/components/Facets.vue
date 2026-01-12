<template>
  <aside
    class="p-4 bg-slate-200 rounded shadow space-y-6"
    aria-labelledby="filters-title"
  >
    <h2 id="filters-title" class="text-lg font-semibold text-gray-900">
      Filters
    </h2>
    <!-- Price Slider -->
    <PriceSlider
      v-if="facets"
      :min="Number(facets.price_min)"
      :max="Number(facets.price_max)"
      @change="updatePriceRange"
      class="mb-4"
    />

    <!-- Order Button -->
    <OrderButton />

    <!-- Clear Filters -->
    <button
      v-if="hasAnyFilter"
      type="button"
      aria-label="Clear all filters"
      @click="clearAll"
      class="mt-2 px-3 py-1 bg-red-500 text-white rounded hover:bg-red-600 focus:outline-none focus:ring-2 focus:ring-red-400"
    >
      Clear filters
    </button>


    <!-- Categories -->
    <section v-if="facets">
      <h3 class="font-bold mb-2 text-gray-800">Categories</h3>
      <ul class="space-y-1">
        <li v-for="c in facets.categories" :key="c.category__id">
          <button
            @click="toggleCategory(c.category__name)"
            :class="[
              'w-full text-left font-semibold text-gray-800 px-2 py-1 rounded-md hover:bg-blue-200 border bg-white',
              selectedCategory === c.category__name ? 'bg-blue-100 font-medium' : ''
            ]"
          >
            {{ c.category__name }} ({{ c.count }})
          </button>
        </li>
      </ul>
    </section>

    <!-- Brands -->
    <section v-if="facets">
      <h3 class="font-semibold mb-2">Brands</h3>
      <ul class="space-y-1">
        <li v-for="b in facets.brands" :key="b.brand__id">
          <button
            @click="toggleBrand(b.brand__name)"
            :class="[
              'w-full text-left px-2 py-1 rounded-md hover:bg-blue-200 bg-white font-semibold text-gray-800',
              selectedBrand === b.brand__name ? 'bg-blue-100 font-medium' : ''
            ]"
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

const facets = computed(() => {
  if (!catalog.facets) return null;

  return {
    ...catalog.facets,
    categories: catalog.facets.categories.map(cat => ({
      ...cat,
      category__name: cat.category__name || 'Uncategorized'
    })),
    brands: catalog.facets.brands.map(brand => ({
      ...brand,
      brand__name: brand.brand__name || 'No Brand'
    }))
  };
});

const selectedCategory = computed(() => catalog.filters?.category ?? null);
const selectedBrand = computed(() => catalog.filters?.brand ?? null);
const hasAnyFilter = computed(() => Object.keys(catalog.filters || {}).length > 0);

function toggleCategory(name: string) {
  catalog.setFilter("category", selectedCategory.value === name ? "" : name);
}

function toggleBrand(name: string) {
  catalog.setFilter("brand", selectedBrand.value === name ? "" : name);
}

function updatePriceRange(range: { min: number; max: number }) {
  catalog.setPriceRange(range.min, range.max);
}

function clearAll() {
  catalog.clearFilters();
}
</script>
