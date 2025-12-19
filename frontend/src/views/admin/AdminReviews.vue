<template>
  <div class="p-6 max-w-5xl mx-auto">

    
    <h3 class=" text-4xl font-bold mb-4">Reviews</h3>
    <button
        @click="goBack"
        class="mb-4 px-4 py-2 rounded-lg bg-white border border-gray-300 text-sm font-medium hover:bg-gray-50 transition shadow-sm"
      >
        ← Back
      </button>

      <div class="flex justify-center">
        <div v-if="admin.error" class="p-3 mb-4 bg-red-50 border border-red-200 text-red-700 rounded-lg text-sm w-fit">
      {{ admin.error }}
    </div>
    <div v-if="admin.message" class="p-3 mb-4 bg-green-50 border border-green-200 text-green-700 rounded-lg text-sm w-fit">
      {{ admin.message }}
    </div>
      </div>

    <!-- Loading -->
    <p v-if="admin.loading" class="text-gray-500">Loading reviews...</p>


    <!-- Error -->
    <p v-if="admin.error" class="text-red-600">{{ admin.error }}</p>

    <!-- Review list -->
    <div v-if="admin.reviews.length" class="space-y-4 mb-6">
      <div
        v-for="review in admin.reviews"
        :key="review.id"
        class="p-4 border rounded-lg bg-gray-50"
        >
        <span class="font-semibold">{{ review.book }}</span>
        <span class="font-medium text-gray-800 ml-3">
            ⭐ {{ review.rating }} / 5
        </span>

        <p class="text-gray-600 mt-2">{{ review.text_review }}</p>

        <p class="text-xs text-gray-600 mt-4 border bg-white w-fit py-1 px-2">
         at {{ new Date(review.created_at).toLocaleString() }} by <strong>UserID #{{ review.user }}</strong>
        </p>

        <!-- 💬 Voting controls -->
        <div class="flex justify-between items-end">

            <!-- 👍 Helpful -->
            
            <div class="flex gap-4 text-sm text-gray-500">
                <span class="mr-4">👍 {{ review.helpful_count }}</span>
                <span>👎 {{ review.not_helpful_count }}</span>
            </div>

            <div v-if="!review.approved" class="flex gap-2">
                <button 
                :disabled="admin.processingReview === review.id"
                class="disabled:opacity-50 px-3 py-1 bg-green-600 text-white rounded"
                @click="approve(review.id)"
                >
                {{ admin.processingReview === review.id ? 'Saving...' : 'Approve' }}
                </button>
                <button class="px-3 py-1 bg-red-600 text-white rounded hover:bg-red-700 transition"
                @click="remove(review.id)">
                Remove
                </button>
            </div>
            <div v-else class="px-3 py-1 text-white bg-green-600 font-semibold w-fit rounded-md border">
                Approved
            </div>

        </div>
            
        </div>

    </div>
    <div v-else class="font-semibold py-4">
        No new reviews
    </div>

  </div>
</template>

<script setup lang="ts">
import { reactive, onMounted, computed } from "vue";
import { useAdminStore } from "../../stores/admin";
import { useRouter } from "vue-router";

const router = useRouter();
const admin = useAdminStore();

onMounted(async() => {
  admin.error = ""
  admin.message = ""
  if (!admin.reviews.length) {
    await admin.fetchReviews();
  }
});

async function approve(id: number) {
    admin.error = ""
    await admin.approveReview(id)
}

function goBack() {
  router.push("/admin");
}

function remove(id: number) {
    admin.error = ""
    admin.removeReview(id)
}
</script>
