<template>
  <main
    class="container mx-auto px-4 py-8"
    role="main"
    aria-labelledby="admin-title"
  >
    <div class="flex justify-center mb-6">
      <button
        @click="mainPage"
        class="px-3 py-1.5 rounded-lg bg-white border border-gray-300 text-sm hover:bg-gray-200 transition"
      >
        ← Main page
      </button>
    </div>

    <h1
      id="admin-title"
      class="text-3xl font-bold text-gray-800 mb-10 text-center"
    >
      Admin management
    </h1>

    <section
      class="flex justify-center"
      aria-label="Admin sections"
    >
      <div class="w-full max-w-xs p-4 bg-white rounded-xl shadow-lg border border-gray-300">
        <nav class="flex flex-col space-y-2">
          <button
            v-for="item in adminLinks"
            :key="item.label"
            @click="item.action"
            class="admin-btn"
          >
            {{ item.label }}
          </button>
        </nav>
      </div>
    </section>
  </main>
</template>

<script setup lang="ts">
import { onMounted } from "vue";
import router from "../../router";
import { useAdminStore } from "../../stores/admin";

const admin = useAdminStore();

onMounted(async () => {
  admin.reviews = [];
  admin.error = "";
  await admin.fetchReviews();
});

const adminLinks = [
  { label: "Categories", action: () => router.push("/admin/categories") },
  { label: "Books", action: () => router.push("/admin/books") },
  { label: "Users", action: () => router.push("/admin/users") },
  { label: "Orders", action: () => router.push("/admin/orders") },
  { label: "Shipping options", action: () => router.push("/admin/shipping-options") },
  { label: "Reviews", action: () => router.push("/admin/reviews") },
  { label: "Import books", action: () => router.push("/admin/bulk-upload") },
];

function mainPage() {
  router.push("/");
}
</script>

<style scoped>
.admin-btn {
  @apply bg-gray-50 py-2 px-4 rounded-lg text-gray-900 font-medium text-center
         hover:bg-gray-100 hover:text-black border border-gray-300 hover:border-gray-400
         transition duration-150 focus:outline-none focus:ring-2 focus:ring-gray-700;
}
</style>
