<template>
  <div v-if="suggestions.length" class="mt-8 bg-gray-200 p-5 rounded-xl">
    <h2 class="text-xl font-semibold text-gray-800 dark:text-gray-00 mb-4">
      You may also like
    </h2>

    <div
      class="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-4"
    >
      <div
        v-for="book in suggestions"
        :key="book.id"
        class="bg-white dark:bg-gray-800 shadow rounded-xl overflow-hidden hover:shadow-lg transition-shadow"
      >
        <button
          @click="goToBook(book.id)"
          class="w-full h-48 block overflow-hidden"
        >
          <img
            :src="book.image || notAvailableImage"
            :alt="book.title"
            class="w-full h-full object-cover"
          />
        </button>

        <div class="p-3">
          <h3
            class="text-sm font-medium text-gray-900 dark:text-gray-100 line-clamp-2"
          >
            {{ book.title }}
          </h3>

          <p
            class="text-xs text-gray-600 dark:text-gray-300 line-clamp-1 mt-1"
          >
            {{ getAuthorNames(book.authors) }}
          </p>

          <p class="text-sm font-semibold text-gray-900 dark:text-gray-50 mt-2">
            €{{ book.price }}
          </p>

          
          <div v-if="book.stock_quantity > 0" class="mb-3">
            <AddToCartButton :book-id="book.id" :quantity="1" />
        </div>

        </div>
      </div>
    </div>
  </div>

  <div v-else-if="loaded" class="mt-6 text-gray-600 dark:text-gray-300 text-sm">
    No suggestions available.
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { useRouter } from "vue-router";
import { useCartStore } from "../../stores/cart";
import AddToCartButton from "./AddToCartButton.vue";
import notAvailableImage from "../../assets/not-available.png"

const suggestions = ref([]);
const loaded = ref(false);
const router = useRouter();
const cartStore = useCartStore();


onMounted(async () => {
    suggestions.value = await cartStore.getCartSuggestions();
    console.log("FRONTEND SUGGESTIONS: ", suggestions.value)
})

const getAuthorNames = (authors) => {
    if (!authors || authors.length === 0) {
        return 'N/A';
    }

    return authors.map(author => author.name).join(", ");
};

const goToBook = (id) => router.push(`/book/${id}`);


</script>
