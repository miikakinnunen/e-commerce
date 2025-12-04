<template>
          <div  class=" flex items-center" style="width: 80px">
            <div class="relative" style="width: 80px; height: 30px;"> 
                <div class="absolute inset-0 text-gray-300 overflow-hidden text-xl" 
                    style="letter-spacing: -1px; width: 80px">
                    ★★★★★
                </div>
                
                <div class="absolute inset-0 text-yellow-300 overflow-hidden text-xl" 
                    :style="{ width: starRatingWidth, letterSpacing: '-1px' }">
                    ★★★★★
                </div>
          </div>
          </div>
</template>

<script setup lang="ts">
import { computed, onMounted } from "vue";
import { useRoute, useRouter } from "vue-router";
import { useCatalogStore } from "../stores/catalog";
import notAvailableImage from "../assets/not-available.png";
import AddToCartButton from "./cart/AddToCartButton.vue";
import { useCartStore } from "../stores/cart";
import LoginBar from "./LoginBar.vue";
import ReviewComponent from "./ReviewComponent.vue";

const route = useRoute();
const router = useRouter();
const catalog = useCatalogStore();
const cartStore = useCartStore();


// onMounted(async () => {
//   console.log("LOGGING BOOKS: ", catalog.books)
//   await catalog.loadCurrentBook(Number(route.params.id));
//   console.log(catalog.currentBook)
// })

const props = defineProps<{
    avg_rating: number;
}>();

function calculateStarWidth(rating: number) {
  if (typeof rating === 'number') {
        // Return the percentage as a string with '%;' appended
        const avg = (rating/5 * 100)
        console.log("AVG RATING %: ", avg)
        return `${avg}%`;
    }
    return '0%'; // Default to 0% width if rating is missing
}

const starRatingWidth = computed(() => {
    return calculateStarWidth(props.avg_rating);
});
// const book = computed(() =>
//   catalog.books.find((b) => b.id === Number(route.params.id))
// );
const book = computed(() => catalog.currentBook);
</script>