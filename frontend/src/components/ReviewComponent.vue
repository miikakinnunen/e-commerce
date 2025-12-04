<template>
  <div class="mt-10">
    <h3 class="text-xl font-semibold mb-4">Reviews</h3>

    <!-- Loading -->
    <p v-if="catalogStore.loading" class="text-gray-500">Loading reviews...</p>

    <!-- Error -->
    <p v-if="catalogStore.error" class="text-red-600">{{ catalogStore.error }}</p>

    <!-- Review list -->
    <div v-if="catalogStore.reviewResponse?.results.length" class="space-y-4 mb-6">
      <div
        v-for="review in catalogStore.reviewResponse.results"
        :key="review.id"
        class="p-4 border rounded-lg bg-gray-50"
      >
        <p class="font-medium text-gray-800">
          ⭐ {{ review.rating }} / 5
        </p>
        <p class="text-gray-600 mt-1">{{ review.text_review }}</p>
        <p class="text-xs text-gray-400 mt-2">
          — {{ review.user }} at {{ new Date(review.created_at).toLocaleString() }}
        </p>
      </div>
    </div>

    <!-- Submit form -->
    <form v-if="catalogStore.reviewResponse?.is_eligible_to_review" @submit.prevent="send" class="flex flex-col gap-3 mt-4">
      <label class="text-sm font-semibold">Rating</label>
      <select
        v-model="form.rating"
        class="border rounded px-2 py-1"
        required
      >
        <option disabled value="">Select rating</option>
        <option v-for="n in 5" :key="n" :value="n">{{ n }}</option>
      </select>

      <label class="text-sm font-semibold">Review</label>
      <textarea
        v-model="form.text_review"
        class="border rounded px-3 py-2"
        rows="3"
        required
      />

      <button
        type="submit"
        class="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 transition"
      >
        Submit review
      </button>
    </form>
  </div>
</template>

<script setup lang="ts">
import { reactive, onMounted, computed } from "vue";
import { useCatalogStore } from "../stores/catalog";

const props = defineProps<{
  bookId: number;
}>();

const catalogStore = useCatalogStore();


const form = reactive({
  rating: null as number | null,
  text_review: "",
});

function send() {
  if (!form.rating) return;

  catalogStore.submitReview({
    book: props.bookId,
    rating: form.rating,
    text_review: form.text_review,
  });

  form.rating = null;
  form.text_review = "";
}

onMounted(async() => {
  await catalogStore.loadReviews(props.bookId);
});
</script>
