<template>
  <div v-if="book">
    <h2>{{ book.title }}</h2>
    <p><strong>Authors:</strong> {{ authorsText }}</p>
    <p><strong>Publisher:</strong> {{ book.brand.name }}</p>
    <p><strong>Description:</strong> {{ book.description }}</p>
    <p><strong>Price:</strong> {{ book.price }}€</p>
    <p><strong>In stock:</strong> {{ book.stock_quantity }}</p>
    <p><strong>Weight:</strong> {{ book.weight_g }} grams / {{ book.weight_oz }}oz</p>
    <p><strong>Dimensions metric:</strong> {{ book.height_cm }}cm x {{ book.width_cm }}cm x {{ book.depth_cm }}cm</p>
    <p><strong>Height:</strong> {{ book.height_cm }}cm, <strong>Width:</strong> {{ book.width_cm }}cm, <strong>Depth:</strong> {{ book.depth_cm }}cm</p>
    <p><strong>Dimension imperial:</strong> {{ book.dimensions_in }}</p>
    <p><strong></strong></p>
    <img
        v-if="book.image"
        :src="book.image"
        :alt="'No image available'"
        class="cover"
      />
      <img
        v-else
        :src="notAvailableImage"
        alt="No image available"
        class="cover"
      />
  </div>
  <div v-else>
    <p>Book not found.</p>
  </div>
</template>

<script setup lang="ts">
import { computed} from "vue";
import { useRoute } from "vue-router";
import { useCatalogStore } from "../stores/catalog";
import notAvailableImage from "../assets/not-available.png";

const route = useRoute();
const catalog = useCatalogStore();

// lookup book from store
const book = computed(() =>
  catalog.books.find((b) => b.id === Number(route.params.id))
);

// derive authors text
const authorsText = computed(() =>
  book.value ? book.value.authors.map((a) => a.name).join(", ") : ""
);
</script>

<style scoped>

.cover {
  max-width: 300px; 
  height: auto; 
  display: block; 
  margin-top: 20px; 
  border: 1px solid #eee; 
}


</style>
