<template>
  <div class="max-w-3xl mx-auto mt-10 p-6 bg-white rounded-xl shadow-md border">
    <button
      @click="goBack"
      class="mb-4 px-3 py-1.5 rounded-lg bg-gray-100 border border-gray-300 text-sm hover:bg-gray-200 transition"
    >
      ← Back
    </button>

    <h2 class="text-2xl font-semibold text-gray-800 mb-6">Manage Categories</h2>

    <!-- Error -->
    <p v-if="store.error" class="text-red-600 mb-4">{{ store.error }}</p>

    <!-- Add Category Form -->
    <div class="mb-6 p-4 border rounded-lg bg-gray-50">
      <h3 class="text-lg font-semibold mb-2">Add New Category</h3>

      <div class="space-y-3">
        <input
          v-model="newName"
          type="text"
          placeholder="Category name"
          class="w-full border p-2 rounded"
        />

        <textarea
          v-model="newDescription"
          placeholder="Description (optional)"
          class="w-full border p-2 rounded"
        />

        <button
          @click="addCategory"
          class="bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700 transition"
        >
          Add Category
        </button>
        <p v-if="store.message" class="text-green-600 mb-4">{{ store.message }}</p>
      </div>
    </div>

    <!-- Loading -->
    <p v-if="store.loading" class="text-gray-600">Loading...</p>

    <!-- Category List -->
    <div v-else>
      <h3 class="text-lg font-semibold mb-4">Existing Categories</h3>

      <div
        v-for="cat in store.categories"
        :key="cat.id"
        class="p-4 border rounded-lg mb-3 flex items-start justify-between bg-gray-50"
      >
        <div class="flex-1">
          <input
            v-model="cat.name"
            class="border p-1 rounded w-full mb-2"
          />
          <textarea
            v-model="cat.description"
            class="border p-1 rounded w-full"
          />
        </div>

        <div class="flex flex-col gap-2 ml-4">
          <button
            @click="saveCategory(cat)"
            class="bg-green-600 text-white px-3 py-1 rounded hover:bg-green-700"
          >
            Save
          </button>

          <button
            @click="deleteCategory(cat.id)"
            class="bg-red-600 text-white px-3 py-1 rounded hover:bg-red-700"
          >
            Delete
          </button>
        </div>
      </div>
    </div>

  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from "vue";
import router from "../../router";
import { useAdminStore } from "../../stores/admin";

const store = useAdminStore();

const newName = ref("");
const newDescription = ref("");

onMounted(() => {
  store.fetchCategories();
});

function goBack() {
  router.push("/admin");
}

async function addCategory() {
  if (!newName.value.trim()) return;

  await store.createCategory({
    name: newName.value,
    description: newDescription.value,
  });

  newName.value = "";
  newDescription.value = "";
}



async function saveCategory(cat: { id: number; name: string; description: string | null }) {
  await store.updateCategory(cat.id, {
    name: cat.name,
    description: cat.description,
  });
}

async function deleteCategory(id: number) {
  await store.deleteCategory(id);
}
</script>
