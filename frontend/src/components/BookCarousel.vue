<template>
  <section class="mb-12">
    <div class="flex items-center justify-between mb-4">
      <h2 class="text-2xl font-semibold text-gray-900">
        {{ title }}
      </h2>

      <!-- <RouterLink
        v-if="link"
        :to="link"
        class="text-sm text-indigo-600 hover:underline"
      >
        View all →
      </RouterLink> -->
    </div>

    <div class="grid gap-6 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4">
      <div
        v-for="book in books"
        :key="book.id"
        class="group border rounded-lg bg-white shadow-sm hover:shadow-md transition"
      >
        <RouterLink :to="`/book/${book.id}`">
          <div class="bg-gray-100 overflow-hidden rounded-t-lg h-60 flex items-center justify-center">
            <img
              v-if="book.image"
              :src="book.image"
              :alt="book.title"
              class="max-h-full max-w-full object-contain rounded-lg border border-gray-200 shadow-sm"
            />
            <img
                v-else
                :src="notAvailableImage"
                alt="No image available"
                class="w-full  rounded-lg border border-gray-200 shadow-sm object-cover opacity-70"
                />
          </div>

          <div class="p-3">
            <h3 class="font-medium text-gray-900 truncate">
              {{ book.title }}
            </h3>

            <p class="text-sm text-gray-600 truncate">
              {{ authorNames(book) }}
            </p>

            <div class="flex items-center justify-between mt-2">
              <span class="font-semibold text-gray-900">
                €{{ book.price }}
              </span>

              <span class="text-sm text-yellow-500">
                ★ {{ book.avg_rating }}
              </span>
            </div>
          </div>
        </RouterLink>
      </div>
    </div>
  </section>
</template>

<script setup lang="ts">
import type { PropType } from "vue";
import notAvailableImage from "../assets/not-available.png";

defineProps({
  title: { type: String, required: true },
  books: { type: Array as PropType<any[]>, required: true },
  //link: { type: String, default: null },
});

function authorNames(book: any) {
  return book.authors?.map((a: any) => a.name).join(", ");
}
</script>
