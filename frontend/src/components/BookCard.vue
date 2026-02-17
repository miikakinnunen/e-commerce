<template>
  <article class="h-full bg-gray-50 ">
    <RouterLink
      :to="`/book/${book.id}`"
      class="flex flex-col p-3 h-full border border-gray-200 rounded-lg 
             hover:shadow-sm transition focus:outline-none focus:ring-2 focus:ring-blue-500"
      :aria-label="`View details for ${book.title}`"
    >
      <h3 class="text-lg font-semibold mb-3 text-gray-700 line-clamp-2 min-h-14 text-center">
        {{ book.title }}
      </h3>
      
      <div class="flex gap-1 flex-1 border bg-white rounded-sm">
        <img
              :src="book.images?.medium || book.image_url || notAvailableImage"
              @error="(e) => (e.target as HTMLImageElement).src = notAvailableImage"
              :alt="`Cover of ${book.title}`"
              loading="lazy"
              :class="[
                'w-24 h-36 object-cover flex-shrink-0 rounded shadow-sm group-hover:scale-105 transition-transform duration-500',
                { 'opacity-60': !book.images?.medium && !book.image_url }
              ]"
            />

        <div class="flex-1 flex flex-col justify-between min-w-0 mt-1">
          <div>
            <p class="text-gray-600 text-sm mb-1 line-clamp-1">
              {{ authorsText }}
            </p>

            <p class="text-blue-600 font-medium mb-1">
              {{ book.price }} €
            </p>

            <p class="text-gray-500 text-sm">
              In stock: {{ book.stock_quantity }}
            </p>
          </div>

          <div class="">
            <StarRatingComponent :avg_rating="book.avg_rating" />
          </div>
        </div>
      </div>
    </RouterLink>
  </article>
</template>


<script setup lang="ts">
import { computed } from "vue";
import type { Book } from "../services/catalog";
import notAvailableImage from "../assets/not-available.png";
import StarRatingComponent from "./StarRatingComponent.vue";

const props = defineProps<{ book: Book }>();

const authorsText = computed(() =>
  props.book.authors?.map(a => a.name).join(", ") || "Unknown author"
);
</script>

