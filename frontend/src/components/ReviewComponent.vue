<template>
  <section class="mt-10" aria-labelledby="reviews-heading">

    <div class="flex items-baseline gap-3 mb-6">
      <h2 id="reviews-heading" class="text-xl font-bold text-gray-900 tracking-tight">
        Reviews
      </h2>
      <div class="flex-1 border-t border-gray-100 self-center" />
    </div>

    <!-- Loading -->
    <div v-if="catalogStore.loading" class="flex items-center gap-2 text-gray-500 text-sm py-4">
      <svg class="w-4 h-4 animate-spin" fill="none" viewBox="0 0 24 24">
        <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"/>
        <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8z"/>
      </svg>
      Loading reviews…
    </div>

    <!-- Error -->
    <div
      v-if="catalogStore.error"
      role="alert"
      class="mb-4 px-4 py-3 bg-red-50 border border-red-100 text-red-500 text-sm rounded-xl"
    >
      {{ catalogStore.error }}
    </div>

    <!-- Reviews list -->
    <div v-if="catalogStore.reviewResponse?.results.length" class="space-y-4 mb-10">
      <article
        v-for="review in catalogStore.reviewResponse.results"
        :key="review.id"
        class="p-5 bg-white border border-gray-100 rounded-2xl shadow-sm"
      >
        <div class="flex items-start justify-between gap-4 mb-3">
          <!-- User + date -->
          <div>
            <p class="text-sm font-semibold text-gray-800">{{ review.user }}</p>
            <time :datetime="review.created_at" class="text-xs text-gray-500">
              {{ new Date(review.created_at).toLocaleDateString(undefined, { year: 'numeric', month: 'short', day: 'numeric' }) }}
            </time>
          </div>
          <!-- Star rating -->
          <div class="flex items-center gap-1 bg-amber-50 px-2.5 py-1 rounded-lg flex-shrink-0">
            <span class="text-amber-400 text-sm" aria-hidden="true">★</span>
            <span class="text-sm font-bold text-amber-700 tabular-nums">{{ review.rating }}/5</span>
          </div>
        </div>

        <p class="text-sm text-gray-600 leading-relaxed">{{ review.text_review }}</p>

        <!-- Voting -->
        <div class="flex items-center gap-3 mt-4 pt-3 border-t border-gray-50">
          <span class="text-xs text-gray-500 mr-1">Helpful?</span>
          <button
            @click="vote(review.id, true)"
            :aria-label="`Mark review by ${review.user} as helpful`"
            class="flex items-center gap-1.5 px-3 py-1 rounded-lg border border-gray-100 text-xs text-gray-500 hover:bg-gray-50 hover:border-gray-200 transition-colors"
          >
            <span aria-hidden="true">👍</span>
            <span class="tabular-nums font-medium">{{ review.helpful_count }}</span>
          </button>
          <button
            @click="vote(review.id, false)"
            :aria-label="`Mark review by ${review.user} as not helpful`"
            class="flex items-center gap-1.5 px-3 py-1 rounded-lg border border-gray-100 text-xs text-gray-500 hover:bg-gray-50 hover:border-gray-200 transition-colors"
          >
            <span aria-hidden="true">👎</span>
            <span class="tabular-nums font-medium">{{ review.not_helpful_count }}</span>
          </button>
        </div>
      </article>
    </div>

    <!-- No reviews yet -->
    <p
      v-else-if="!catalogStore.loading"
      class="text-sm text-gray-500 mb-8"
    >
      No reviews yet. Be the first to share your thoughts.
    </p>

    <!-- Submit review form -->
    <div
      v-if="catalogStore.reviewResponse?.is_eligible_to_review"
      class="bg-gray-50 border border-gray-100 rounded-2xl p-6 max-w-lg"
      aria-labelledby="review-form-heading"
    >
      <h3 id="review-form-heading" class="text-sm font-semibold tracking-widest text-gray-500 uppercase mb-5">
        Write a review
      </h3>

      <form @submit.prevent="send" class="flex flex-col gap-4">
        <div>
          <label for="rating" class="block text-sm font-medium text-gray-700 mb-1">Rating</label>
          <select
            id="rating"
            v-model="form.rating"
            required
            class="w-full border border-gray-200 rounded-xl px-3 py-2 text-sm text-gray-700 bg-white focus:outline-none focus:ring-2 focus:ring-violet-300 transition"
          >
            <option disabled value="">Select a rating</option>
            <option v-for="n in 5" :key="n" :value="n">{{ n }} star{{ n > 1 ? 's' : '' }}</option>
          </select>
        </div>

        <div>
          <label for="review-text" class="block text-sm font-medium text-gray-700 mb-1">Your review</label>
          <textarea
            id="review-text"
            v-model="form.text_review"
            rows="4"
            required
            placeholder="What did you think of this book?"
            class="w-full border border-gray-200 rounded-xl px-3 py-2 text-sm text-gray-700 placeholder-gray-300 focus:outline-none focus:ring-2 focus:ring-violet-300 transition resize-none"
          />
        </div>

        <button
          type="submit"
          class="self-start px-6 py-2.5 rounded-xl text-sm font-semibold bg-gray-900 text-white hover:bg-gray-700 transition-colors"
        >
          Submit review
        </button>
      </form>
    </div>

  </section>
</template>

<script setup lang="ts">
import { reactive, onMounted } from "vue";
import { useCatalogStore } from "../stores/catalog";

const props = defineProps<{ bookId: number }>();
const catalogStore = useCatalogStore();

const form = reactive({
  rating: null as number | null,
  text_review: "",
});

function vote(review_id: number, vote: boolean) {
  if (catalogStore.currentBook) {
    catalogStore.submitRateReview(vote, review_id);
  } else {
    catalogStore.error = "Cannot find book";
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

onMounted(async () => {
  catalogStore.error = "";
  await catalogStore.loadReviews(props.bookId);
});
</script>