<template>
  
  <div v-if="book" class="max-w-4xl mx-auto mt-8 p-6 bg-white rounded-xl shadow-md relative">
    <button
      @click="goBack"
      class="mb-4 px-3 py-1.5 rounded-lg bg-gray-100 border border-gray-300 text-sm hover:bg-gray-200 transition"
    >
      ← Back
    </button>



    <div class="grid md:grid-cols-[280px_1fr] gap-6 md:gap-8">
      <!-- Image Section -->
      <!-- <div class="login-bar absolute top-0 right-0">
        <LoginBar />
      </div> -->
      <div class="flex justify-center items-start">
        <img
          v-if="book.image"
          :src="book.image"
          :alt="book.title"
          class="w-full max-w-[250px] rounded-lg border border-gray-200 shadow-sm object-cover"
        />
        <img
          v-else
          :src="notAvailableImage"
          alt="No image available"
          class="w-full max-w-[250px] rounded-lg border border-gray-200 shadow-sm object-cover opacity-70"
        />
      </div>

      <!-- Info Section -->
      <div class="flex flex-col gap-2">
        <div v-if="book.stock_quantity > 0" class="mb-3">
          <AddToCartButton :book-id="book.id" :quantity="1" />

        </div>
        
        <div class="flex items-center mb-1">
          <h1 class="text-2xl font-semibold text-gray-800 mr-3">
              {{ book.title }}
          </h1>

          <!-- SWITCHED TO STAR COMPONENT
              <div class="ml-3 flex items-center" style="width: 80px">
                <div class="relative" style="width: 80px; height: 30px;"> 
                    <div class="absolute inset-0 text-gray-300 overflow-hidden text-xl" 
                        style="letter-spacing: -1px; width: 80px">
                        ★★★★★
                    </div>
                    
                    <div class="absolute inset-0 text-yellow-300 overflow-hidden text-xl" 
                        :style="{ width: starRatings(book.avg_rating), letterSpacing: '-1px' }">
                        ★★★★★
                    </div>
                </div>
                
              
            <span class="ml-2 font-medium text-gray-700 text-base">
                  ({{ book.avg_rating  }})
              </span>
          </div>-->
          

    <StarRatingComponent :avg_rating="book.avg_rating"/>
      </div>

      
        <p class="text-gray-600"><strong>Authors:</strong> {{ authorsText || "Unknown author"}}</p>
        <p class="text-gray-700"><strong>Publisher:</strong> {{ book.brand?.name || "No brand"}}</p>
        <p class="text-gray-700 my-2"><strong>Description:</strong> {{ book.description || "No description"}}</p>

        <div class="mt-2 flex flex-col gap-1">
          <p class="text-green-700 font-medium"><strong>Price:</strong> {{ book.price }}€</p>
          <p class="text-gray-600">In stock: {{ book.stock_quantity }}</p>
        </div>

        <div class="mt-3 text-gray-700 text-sm space-y-1">
          <p><strong>Weight:</strong> {{ book.weight_g }} g / {{ book.weight_oz }} oz</p>
          <p>
            <strong>Size (metric):</strong>
            {{ book.height_cm }}×{{ book.width_cm }}×{{ book.depth_cm }} cm
          </p>
          <p><strong>Size (imperial):</strong> {{ book.dimensions_in }}</p>
        </div>
      </div>
    </div>
    <div v-if="cartStore.error" class="flex justify-center rounded p-3 text-center bg-red-100 text-md font-bold mt-4 text-red-500">{{ cartStore.error }}</div>
  <ReviewComponent :book-id="book.id"/>
  </div>

  <div v-else class="text-center mt-10 text-gray-500 text-lg">
    <p>Book not found.</p>
  </div>

  

  

</template>

<script setup lang="ts">
import { useHead } from "@vueuse/head";
import { computed, onMounted, watch } from "vue";
import { useRoute, useRouter } from "vue-router";
import { useCatalogStore } from "../stores/catalog";
import notAvailableImage from "../assets/not-available.png";
import AddToCartButton from "./cart/AddToCartButton.vue";
import { useCartStore } from "../stores/cart";
import LoginBar from "./LoginBar.vue";
import ReviewComponent from "./ReviewComponent.vue";
import StarRatingComponent from "./StarRatingComponent.vue";

const route = useRoute();
const router = useRouter();
const catalog = useCatalogStore();
const cartStore = useCartStore();
const book = computed(() => catalog.currentBook);

const authorsText = computed(() =>
  book.value ? book.value.authors.map((a) => a.name).join(", ") : ""
);



onMounted(async () => {
  catalog.currentBook = null
  console.log("LOGGING BOOKS: ", catalog.books)
  await catalog.loadCurrentBook(Number(route.params.id));
  console.log(catalog.currentBook)
})

function starRatings(rating: number) {
  if (typeof rating === 'number') {
        // Return the percentage as a string with '%;' appended
        const avg = (rating/5 * 100)
        console.log("AVG RATING %: ", avg)
        return `${avg}%`;
    }
    return '0%'; // Default to 0% width if rating is missing
}

// const book = computed(() =>
//   catalog.books.find((b) => b.id === Number(route.params.id))
// );

useHead(() => {
  if (!book.value) {
    return {
      title: `Loading book… | Niinuli's book shop`
    }
  }

  return {
    title: `${book.value.title} | Niinuli's book shop`,
    meta: [
      {
        name: 'description',
        content:
          book.value.description?.slice(0, 155) ||
          `Buy ${book.value.title} online.`
      }
    ],
    link: [
      {
        rel: 'canonical',
        href: `https://localhost:5173/book/${route.params.id}`
      }
    ]
  }
})

function goBack() {
  cartStore.error = null
  router.back();
}
</script>
