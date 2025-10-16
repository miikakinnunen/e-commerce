<template>
  <div v-if="book" class="book-details">
    <button class="back-btn" @click="goBack">← Back</button>

    <div class="book-grid">
      <div class="image-section">
        <img
          v-if="book.image"
          :src="book.image"
          :alt="book.title"
          class="cover"
        />
        <img
          v-else
          :src="notAvailableImage"
          alt="No image available"
          class="cover placeholder"
        />
      </div>

      <div class="info-section">
        <div class="add-to-cart-container" v-if="book.stock_quantity > 0">
            <AddToCartButton :book-id="book.id" :quantity="1" />
        </div>
        <h2 class="title">{{ book.title }}</h2>
        <p class="authors"><strong>Authors:</strong> {{ authorsText }}</p>
        <p><strong>Publisher:</strong> {{ book.brand.name }}</p>
        <p class="description"><strong>Description:</strong> {{ book.description }}</p>

        <div class="price-stock">
          <p class="price"><strong>Price:</strong> {{ book.price }}€</p>
          <p class="stock">In stock: {{ book.stock_quantity }}</p>
        </div>

        <div class="dimensions">
          <p><strong>Weight:</strong> {{ book.weight_g }} g / {{ book.weight_oz }} oz</p>
          <p><strong>Size (metric):</strong> {{ book.height_cm }}×{{ book.width_cm }}×{{ book.depth_cm }} cm</p>
          <p><strong>Size (imperial):</strong> {{ book.dimensions_in }}</p>
        </div>
      </div>
    </div>
  </div>

  <div v-else class="not-found">
    <p>Book not found.</p>
  </div>
</template>

<script setup lang="ts">
import { computed } from "vue";
import { useRoute, useRouter } from "vue-router";
import { useCatalogStore } from "../stores/catalog";
import notAvailableImage from "../assets/not-available.png";
import AddToCartButton from "./cart/AddToCartButton.vue";

const route = useRoute();
const router = useRouter();
const catalog = useCatalogStore();

const book = computed(() =>
  catalog.books.find((b) => b.id === Number(route.params.id))
);

const authorsText = computed(() =>
  book.value ? book.value.authors.map((a) => a.name).join(", ") : ""
);

function goBack() {
  router.back();
}
</script>

<style scoped>
.book-details {
  padding: 24px;
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
  max-width: 900px;
  margin: 30px auto;
  font-family: system-ui, sans-serif;
}

.back-btn {
  background: #f4f4f4;
  border: 1px solid #ddd;
  padding: 6px 14px;
  border-radius: 8px;
  cursor: pointer;
  font-size: 0.9rem;
  margin-bottom: 16px;
  transition: background 0.2s ease;
}

.back-btn:hover {
  background: #eaeaea;
}

.book-grid {
  display: grid;
  grid-template-columns: 280px 1fr;
  gap: 24px;
  align-items: start;
}

.image-section {
  display: flex;
  justify-content: center;
  align-items: flex-start;
}

.cover {
  width: 100%;
  max-width: 250px;
  border-radius: 8px;
  border: 1px solid #eee;
  object-fit: cover;
  box-shadow: 0 2px 5px rgba(0, 0, 0, 0.05);
}

.placeholder {
  opacity: 0.7;
}

.info-section {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.title {
  font-size: 1.8rem;
  font-weight: 600;
  margin-bottom: 8px;
  color: #333;
}

.authors {
  color: #555;
}

.description {
  color: #444;
  margin: 10px 0;
  line-height: 1.5;
}

.price-stock {
  margin-top: 10px;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.price {
  color: #1b5e20;
  font-weight: 600;
}

.stock {
  color: #555;
}

.dimensions {
  margin-top: 12px;
  font-size: 0.95rem;
  color: #444;
}

.not-found {
  text-align: center;
  margin-top: 40px;
  font-size: 1.2rem;
  color: #666;
}


@media (max-width: 700px) {
  .book-grid {
    grid-template-columns: 1fr;
  }
  .image-section {
    justify-content: center;
  }
}
</style>
