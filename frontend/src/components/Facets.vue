<!--Facets-->
<template>
  <aside
  class="p-4 bg-white rounded-xl shadow-xl space-y-6 border border-gray-300"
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
      <button
        type="button"
        :class="categoriesOpen ? 'w-full flex items-center justify-between text-gray-900 bg-gray-200 rounded-lg p-2 font-semibold border-gray-400 border' : 'w-full flex items-center justify-between text-gray-900 bg-gray-200 rounded-lg p-2 font-semibold'"
        @click="categoriesOpen = !categoriesOpen"
        :aria-expanded="categoriesOpen"
      >
        <span>Categories</span>
        <span
          class="transition-transform"
          :class="categoriesOpen ? 'rotate-180' : ''"
          aria-hidden="true"
        >
          ▼
        </span>
      </button>

      <ul v-show="categoriesOpen" class="mt-3 space-y-1">
        <li v-for="c in facets.categories" :key="c.category__id">
          <button
            @click="toggleCategory(c.category__name)"
            :class="[
              'w-full text-left px-3 py-2 rounded-lg border text-sm font-semibold transition',
              selectedCategory === c.category__name
                ? 'bg-gray-800 border-blue-500 border-4 rounded text-white'
                : 'bg-gray-800 border-gray-200 hover:bg-gray-950 hover:font-extrabold text-white'
            ]"
          >
            {{ c.category__name }}
            <span class="text-white">({{ c.count }})</span>
          </button>
        </li>
      </ul>
    </section>


    <!-- Brands -->
    <section v-if="facets">
      <button
        type="button"
        :class="brandsOpen ? 'w-full flex items-center justify-between text-gray-900 bg-gray-200 rounded-lg p-2 font-semibold border-gray-400 border' : 'w-full flex items-center justify-between text-gray-900 bg-gray-200 rounded-lg p-2 font-semibold'"
        @click="brandsOpen = !brandsOpen"
        :aria-expanded="brandsOpen"
      >
        <span>Brands</span>
        <span
          class="transition-transform"
          :class="brandsOpen ? 'rotate-180' : ''"
          aria-hidden="true"
        >
          ▼
        </span>
      </button>

      <ul v-show="brandsOpen" class="mt-3 space-y-1">
        <li v-for="b in facets.brands" :key="b.brand__id">
          <button
            @click="toggleBrand(b.brand__name)"
            :class="[
              'w-full text-left px-3 py-2 rounded-lg border text-sm font-semibold transition',
              selectedBrand === b.brand__name
                ? 'bg-gray-800 border-blue-400 border-4 text-white'
                : 'bg-gray-800 border-gray-200 hover:bg-gray-950 hover:font-extrabold text-white'
            ]"
          >
            {{ b.brand__name }}
            <span class="text-white">({{ b.count }})</span>
          </button>
        </li>
      </ul>
    </section>

  </aside>
</template>

<script setup lang="ts">
import { computed, ref } from "vue";
import { useCatalogStore } from "../stores/catalog";
import PriceSlider from "./PriceSlider.vue";
import OrderButton from "./OrderButton.vue";

const categoriesOpen = ref(true);
const brandsOpen = ref(true);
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
