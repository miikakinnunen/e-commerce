<template>
  <aside
    v-if="suggestions.length"
    class="mt-8 bg-white p-5 rounded-xl"
    aria-labelledby="cart-suggestions-heading"
  >
    <h2
      id="cart-suggestions-heading"
      class="text-xl font-semibold text-gray-800 mb-4"
    >
      You may also like
    </h2>

    <ul
      class="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-4"
      role="list"
    >
      <li
        v-for="book in suggestions"
        :key="book.id"
        class="bg-white shadow rounded-xl overflow-hidden border border-gray-200 hover:shadow-lg transition-shadow focus-within:ring-2 focus-within:ring-blue-500"
      >
        <!-- Navigation should be a link -->
        <RouterLink
          :to="`/book/${book.id}`"
          class="block h-48 overflow-hidden focus:outline-none"
        >
          <img
            :src="book.images?.medium || notAvailableImage"
            :alt="`Cover of ${book.title}`"
            class="w-full h-full object-cover"
            loading="lazy"
          />
        </RouterLink>

        <div class="p-3 flex flex-col h-full">
          <h3
            class="text-sm font-medium text-gray-900 line-clamp-2"
          >
            {{ book.title }}
          </h3>

          <p
            class="text-xs text-gray-600 line-clamp-1 mt-1"
          >
            {{ getAuthorNames(book.authors) }}
          </p>

          <p class="text-sm font-semibold text-gray-900 mt-2">
            €{{ book.price }}
          </p>

          <div
            v-if="book.stock_quantity > 0"
            class="mt-3"
          >
            <AddToCartButton
              :book-id="book.id"
              :quantity="1"
            />
          </div>
        </div>
      </li>
    </ul>
  </aside>

  <p
    v-else-if="loaded"
    class="mt-6 text-gray-600 text-sm"
    role="status"
  >
    No suggestions available.
  </p>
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
