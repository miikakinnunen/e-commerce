<template>
  <article
    class="flex gap-3 p-3 border border-gray-200 rounded-lg cursor-pointer hover:shadow-sm transition"
    @click="goToDetails"
  >
    <img
      v-if="book.image"
      :src="book.image"
      alt="Book cover"
      class="w-24 h-36 object-cover rounded"
    />
    <img
      v-else
      :src="notAvailableImage"
      alt="No image available"
      class="w-24 h-36 object-cover rounded"
    />

    <div class="flex-1 flex flex-col justify-between">
      <div>
        <h3 class="text-lg font-semibold mb-1">{{ book.title }}</h3>
        
        <p class="text-gray-600 mb-1">{{ authorsText }}</p>
        <p class="text-blue-600 font-medium mb-1">{{ book.price }}€</p>
        <p class="text-gray-500 text-sm">In stock: {{ book.stock_quantity }}</p>
        <p class="m-0">
          <StarRatingComponent :avg_rating="book.avg_rating"/>
        </p> 
      </div>
    </div>
  </article>
</template>

<script setup lang="ts">
import { computed } from "vue";
import { useRouter } from "vue-router";
import type { Book } from "../services/catalog";
import notAvailableImage from "../assets/not-available.png";
import StarRatingComponent from "./StarRatingComponent.vue";


const props = defineProps<{ book: Book }>();
const router = useRouter();

const authorsText = computed(() =>
  props.book.authors.map((a) => a.name).join(", ")
);

function goToDetails() {
  router.push(`/book/${props.book.id}`);
  console.log("PROPS DETAIL: ", props.book.id)
}
</script>
