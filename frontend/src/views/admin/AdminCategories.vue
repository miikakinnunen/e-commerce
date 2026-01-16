<template>
  <main
    class="max-w-3xl mx-auto mt-10 p-6 bg-white rounded-xl shadow-md border"
    role="main"
    aria-labelledby="categories-title"
  >
    <!-- Back -->
    <button
      @click="goBack"
      class="mb-4 px-3 py-1.5 rounded-lg bg-gray-100 border border-gray-300 text-sm hover:bg-gray-200 transition"
    >
      ← Back
    </button>

    <!-- Title -->
    <h1
      id="categories-title"
      class="text-2xl font-semibold text-gray-800 mb-6"
    >
      Manage categories
    </h1>

    <!-- Error -->
    <p
      v-if="store.error"
      class="text-red-600 mb-4"
      role="alert"
    >
      {{ store.error }}
    </p>

    <!-- Add category -->
    <section
      class="mb-6 p-4 border rounded-lg bg-gray-50"
      aria-labelledby="add-category-title"
    >
      <h2
        id="add-category-title"
        class="text-lg font-semibold mb-3"
      >
        Add new category
      </h2>

      <div class="space-y-3">
        <input
          v-model="newName"
          type="text"
          placeholder="Category name"
          class="input"
        />

        <textarea
          v-model="newDescription"
          placeholder="Description (optional)"
          class="input"
        />

        <button
          @click="addCategory"
          :disabled="store.loading || !newName.trim()"
          class="bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700 disabled:opacity-50"
        >
          Add category
        </button>

        <p
          v-if="store.message"
          class="text-green-600"
          role="status"
        >
          {{ store.message }}
        </p>
      </div>
    </section>

    <!-- Loading -->
    <p v-if="store.loading" class="text-gray-600">
      Loading categories…
    </p>

    <!-- Category list -->
    <section v-else>
      <h2 class="text-lg font-semibold mb-4">
        Existing categories
      </h2>

      <div
        v-for="cat in editableCategories"
        :key="cat.id"
        class="p-4 border rounded-lg mb-3 flex items-start justify-between bg-gray-50"
      >
        <div class="flex-1 space-y-2">
          <input
            v-model="cat.name"
            class="input"
            aria-label="Category name"
          />

          <textarea
            v-model="cat.description"
            class="input"
            aria-label="Category description"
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
    </section>
  </main>
</template>

<script setup lang="ts">
import { ref, onMounted, watch } from "vue";
import router from "../../router";
import { useAdminStore } from "../../stores/admin";

const store = useAdminStore();

const newName = ref("");
const newDescription = ref("");

// IMPORTANT: do not edit store objects directly
const editableCategories = ref<
  { id: number; name: string; description: string | null }[]
>([]);

onMounted(async () => {
  store.error = "";
  store.message = "";
  await store.fetchCategories();
});

// Sync local editable copy when store updates
watch(
  () => store.categories,
  (cats) => {
    editableCategories.value = cats.map((c) => ({ ...c }));
  },
  { immediate: true }
);

function goBack() {
  router.push("/admin");
}

async function addCategory() {
  if (!newName.value.trim()) return;

  await store.createCategory({
    name: newName.value.trim(),
    description: newDescription.value || null,
  });

  newName.value = "";
  newDescription.value = "";
}

async function saveCategory(cat: {
  id: number;
  name: string;
  description: string | null;
}) {
  await store.updateCategory(cat.id, {
    name: cat.name.trim(),
    description: cat.description,
  });
}

async function deleteCategory(id: number) {
  if (!confirm("Delete this category?")) return;
  await store.deleteCategory(id);
}
</script>

<style scoped>
.input {
  @apply w-full border border-gray-300 rounded p-2
         focus:outline-none focus:ring-2 focus:ring-blue-500;
}
</style>
