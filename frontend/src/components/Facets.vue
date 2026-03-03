<!--Facets-->
<template>
  <aside class="p-5 bg-white rounded-2xl shadow-sm space-y-5 border border-gray-100">
    <div class="flex items-center gap-2 pb-1 border-b border-gray-100">
      <svg class="w-4 h-4 text-gray-700" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" d="M3 4h18M7 8h10M11 12h4" />
      </svg>
      <h2 id="filters-title" class="text-sm font-semibold tracking-widest text-gray-700 uppercase">
        Filters
      </h2>
    </div>

    <!-- Price Slider -->
    <PriceSlider
      v-if="facets"
      :min="Number(facets.price_min)"
      :max="Number(facets.price_max)"
      @change="updatePriceRange"
      class="mb-1"
    />

    <!-- Order Button -->
    <OrderButton />

    <!-- Clear Filters -->
    <button
      v-if="hasAnyFilter"
      type="button"
      aria-label="Clear all filters"
      @click="clearAll"
      class="w-full mt-1 px-3 py-2 text-xs font-semibold tracking-wide text-red-500 border border-red-200 bg-red-50 rounded-lg hover:bg-red-100 hover:border-red-300 transition-colors focus:outline-none focus:ring-2 focus:ring-red-300"
    >
      ✕ Clear all filters
    </button>

    <!-- Categories -->
    <section v-if="facets" class="space-y-2">
      <button
        type="button"
        class="w-full flex items-center justify-between px-1 py-1 text-md font-semibold tracking-widest text-gray-800 uppercase hover:text-gray-600 transition-colors"
        @click="categoriesOpen = !categoriesOpen"
        :aria-expanded="categoriesOpen"
      >
        <span>Categories</span>
        <span
          class="text-gray-800 transition-transform duration-200"
          :class="categoriesOpen ? 'rotate-180' : ''"
          aria-hidden="true"
        >
          ▾
        </span>
      </button>

      <ul v-show="categoriesOpen" class="space-y-1">
        <li v-for="c in facets.categories" :key="c.category__id">
          <button
            @click="toggleCategory(c.category__name)"
            :class="[
              'w-full text-left px-3 py-2 rounded-lg text-md transition-all duration-150 flex justify-between items-center',
              selectedCategory === c.category__name
                ? 'bg-gray-900 text-white font-semibold shadow-sm'
                : 'text-gray-700 hover:bg-gray-100 hover:text-gray-900'
            ]"
          >
            <span>{{ c.category__name }}</span>
            <span :class="selectedCategory === c.category__name ? 'text-white' : 'text-gray-500'" class="text-md tabular-nums">{{ c.count }}</span>
          </button>
        </li>
      </ul>
    </section>

    <div v-if="facets" class="border-t border-gray-100" />

    <!-- Brands -->
    <section v-if="facets" class="space-y-2">
      <button
        type="button"
        class="w-full flex items-center justify-between px-1 py-1 text-md font-semibold tracking-widest text-gray-800 uppercase hover:text-gray-600 transition-colors"
        @click="brandsOpen = !brandsOpen"
        :aria-expanded="brandsOpen"
      >
        <span>Brands</span>
        <span
          class="text-gray-800 transition-transform duration-200"
          :class="brandsOpen ? 'rotate-180' : ''"
          aria-hidden="true"
        >
          ▾
        </span>
      </button>

      <ul v-show="brandsOpen" class="space-y-1">
        <li v-for="b in facets.brands" :key="b.brand__id">
          <button
            @click="toggleBrand(b.brand__name)"
            :class="[
              'w-full text-left px-3 py-2 rounded-lg text-md transition-all duration-150 flex justify-between items-center',
              selectedBrand === b.brand__name
                ? 'bg-gray-900 text-white font-semibold shadow-sm'
                : 'text-gray-700 hover:bg-gray-100 hover:text-gray-900'
            ]"
          >
            <span>{{ b.brand__name }}</span>
            <span :class="selectedBrand === b.brand__name ? 'text-white' : 'text-gray-500'" class="text-md tabular-nums">{{ b.count }}</span>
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