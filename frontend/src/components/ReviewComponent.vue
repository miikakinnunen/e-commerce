<template>
  <section class="mt-12" aria-labelledby="reviews-heading">
    <h2 id="reviews-heading" class="text-2xl font-semibold mb-6">
      Reviews
    </h2>

    <!-- Loading -->
    <p v-if="catalogStore.loading" class="text-gray-500">
      Loading reviews…
    </p>

    <!-- Error -->
    <p
      v-if="catalogStore.error"
      role="alert"
      class="text-red-600 font-medium"
    >
      {{ catalogStore.error }}
    </p>

    <!-- Reviews list -->
    <div
      v-if="catalogStore.reviewResponse?.results.length"
      class="space-y-5 mb-8"
    >
      <article
        v-for="review in catalogStore.reviewResponse.results"
        :key="review.id"
        class="p-5 border rounded-xl bg-gray-50"
      >
        <!-- Rating -->
        <p class="font-semibold text-gray-800">
          Rating: {{ review.rating }} / 5
        </p>

        <!-- Review text -->
        <p class="text-gray-700 mt-2 leading-relaxed">
          {{ review.text_review }}
        </p>

        <!-- Author & date -->
        <p class="text-xs text-gray-500 mt-3">
          — {{ review.user }},
          <time :datetime="review.created_at">
            {{ new Date(review.created_at).toLocaleDateString() }}
          </time>
        </p>

        <!-- Voting -->
        <div class="flex items-center gap-4 mt-4">
          <button
            @click="vote(review.id, true)"
            :aria-label="`Mark review by ${review.user} as helpful`"
            class="flex items-center gap-1 px-3 py-1.5 rounded-lg border hover:bg-gray-100 transition"
          >
            👍 <span>{{ review.helpful_count }}</span>
          </button>

          <button
            @click="vote(review.id, false)"
            :aria-label="`Mark review by ${review.user} as not helpful`"
            class="flex items-center gap-1 px-3 py-1.5 rounded-lg border hover:bg-gray-100 transition"
          >
            👎 <span>{{ review.not_helpful_count }}</span>
          </button>
        </div>
      </article>
    </div>

    <!-- Submit review -->
    <form
      v-if="catalogStore.reviewResponse?.is_eligible_to_review"
      @submit.prevent="send"
      class="max-w-md flex flex-col gap-4"
      aria-labelledby="review-form-heading"
    >
      <h3 id="review-form-heading" class="text-lg font-semibold">
        Write a review
      </h3>

      <div>
        <label for="rating" class="block text-sm font-medium">
          Rating
        </label>
        <select
          id="rating"
          v-model="form.rating"
          required
          class="mt-1 w-full border rounded px-2 py-1"
        >
          <option disabled value="">Select rating</option>
          <option v-for="n in 5" :key="n" :value="n">
            {{ n }}
          </option>
        </select>
      </div>

      <div>
        <label for="review-text" class="block text-sm font-medium">
          Review
        </label>
        <textarea
          id="review-text"
          v-model="form.text_review"
          rows="4"
          required
          class="mt-1 w-full border rounded px-3 py-2"
        />
      </div>

      <button
        type="submit"
        class="self-start bg-blue-600 text-white px-5 py-2 rounded-lg hover:bg-blue-700 transition"
      >
        Submit review
      </button>
    </form>
  </section>
</template>


<script setup lang="ts">
import { reactive, onMounted, computed } from "vue";
import { useCatalogStore } from "../stores/catalog";
import { submitReview } from "../services/catalog";

const props = defineProps<{
  bookId: number;
}>();

const catalogStore = useCatalogStore();


const form = reactive({
  rating: null as number | null,
  text_review: "",
});

function vote(review_id: number, vote: boolean) {
  if (catalogStore.currentBook) {
    
    catalogStore.submitRateReview(vote, review_id)
  } else {
    catalogStore.error = "Cannot find book t"
  }
}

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
  catalogStore.error = ""
  await catalogStore.loadReviews(props.bookId);
});
</script>
