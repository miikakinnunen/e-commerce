<template>
  <div class="p-6 max-w-4xl mx-auto">
    <h1 class="text-2xl font-bold mb-6">Manage Books</h1>

    <button
      @click="goBack"
      class="mb-4 px-3 py-1.5 rounded-lg bg-gray-100 border border-gray-300 text-sm hover:bg-gray-200 transition"
    >
      ← Back
    </button>

    <!-- Add New -->
    <div class="flex justify-end mb-4">
      <button
        @click="addNew"
        class="px-3 py-1.5 rounded-lg bg-gray-100 border border-gray-300 text-sm hover:bg-gray-200 transition"
      >
        + New Book
      </button>
    </div>

    <!-- CREATE / EDIT FORM -->
    <div
      v-if="editingId !== null"
      class="border rounded bg-gray-100 shadow mb-6 px-4 py-6 space-y-4"
    >
      <h2 class="font-semibold">
        {{ editingId === -1 ? "New Book" : "Edit Book" }}
      </h2>

      <!-- TITLE -->
      <div>
        <label class="block text-sm font-medium">Title</label>
        <input v-model="form.title" class="input w-full" />
      </div>

      <!-- DESCRIPTION -->
      <div>
        <label class="block text-sm font-medium">Description</label>
        <textarea v-model="form.description" rows="3" class="input w-full" />
      </div>

      <!-- PRICE / STOCK -->
      <div class="grid md:grid-cols-2 gap-4">
        <div>
          <label class="block text-sm font-medium">Price (€)</label>
          <input type="number" v-model.number="form.price" class="input w-full" />
        </div>
        <div>
          <label class="block text-sm font-medium">Stock</label>
          <input type="number" v-model.number="form.stock_quantity" class="input w-full" />
        </div>
      </div>

      <!-- IMAGE -->
      <div>
        <label class="block text-sm font-medium">Book Image</label>
        <input type="file" accept="image/*" @change="onImageSelect" />
      </div>

      <div>
        <label class="block text-sm font-medium">Image URL</label>
        <input v-model="form.image_url" class="input w-full" />
      </div>

      <!-- ISBN -->
      <div>
        <label class="block text-sm font-medium">ISBN</label>
        <input v-model="form.isbn" class="input w-full" />
      </div>

      <!-- DIMENSIONS -->
      <div class="grid grid-cols-2 md:grid-cols-4 gap-4">
        <input type="number" placeholder="Weight (g)" v-model.number="form.weight_g" class="input" />
        <input type="number" placeholder="Height (cm)" v-model.number="form.height_cm" class="input" />
        <input type="number" placeholder="Width (cm)" v-model.number="form.width_cm" class="input" />
        <input type="number" placeholder="Depth (cm)" v-model.number="form.depth_cm" class="input" />
      </div>

      <!-- CATEGORY -->
      <div>
        <label class="block text-sm font-medium">Category</label>
        <select v-model="form.category" class="input">
          <option v-for="c in admin.categories" :key="c.id" :value="c.id">
            {{ c.name }}
          </option>
        </select>
      </div>

      <!-- BRAND -->
      <div>
        <label class="block text-sm font-medium">Brand / Publisher</label>
        <select v-model="form.brand" class="input mb-2">
          <option value="">Select existing brand</option>
          <option v-for="b in admin.brands" :key="b.id" :value="b.id">
            {{ b.name }}
          </option>
        </select>
        <input v-model="form.brand_name" placeholder="Or add new brand" class="input w-full" />
      </div>

      <!-- AUTHORS -->
      <div>
        <label class="block text-sm font-medium">Authors</label>
        <div class="flex gap-3">
          <select multiple v-model="selectedAuthors" class="input h-32 w-1/2">
            <option v-for="a in admin.authors" :key="a.id" :value="a.id">
              {{ a.name }}
            </option>
          </select>
          <input
            v-model="newAuthorInput"
            placeholder="New authors (comma separated)"
            class="input w-1/2"
          />
        </div>
      </div>

      <div class="flex gap-2 pt-4">
        <button @click="save" class="btn">Save</button>
        <button @click="cancel" class="btn">Cancel</button>
        <button
          v-if="editingId !== -1"
          @click="remove(editingId)"
          class="btn"
        >
          Delete
        </button>
      </div>

      <p v-if="admin.error" class="text-red-600">{{ admin.error }}</p>
      <p v-if="admin.message" class="text-green-600">{{ admin.message }}</p>
    </div>

    <!-- SEARCH -->
    <input
      v-model="search"
      @input="onSearch"
      placeholder="Search by title, ISBN or ID…"
      class="w-full p-2 border rounded mb-4"
    />

    <!-- LIST -->
    <div class="space-y-2">
      <div
        v-for="book in admin.books"
        :key="book.id"
        class="border rounded bg-white shadow"
      >
        <button
          class="flex justify-between w-full p-3 text-left hover:bg-gray-50"
          @click="openEditor(book)"
        >
          <div>
            <div class="font-semibold">{{ book.title }}</div>
            <div class="text-sm text-gray-600">
              {{ book.authors.map(a => a.name).join(", ") }}
            </div>
          </div>
          <span>▶</span>
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from "vue";
import { useAdminStore } from "../../stores/admin";
import router from "../../router";

const admin = useAdminStore();

const editingId = ref<number | null>(null);
const search = ref("");

const form = ref<any>({});
const selectedAuthors = ref<number[]>([]);
const newAuthorInput = ref("");
const imageFile = ref<File | null>(null);

onMounted(async () => {
  await Promise.all([
    admin.fetchCategories(),
    admin.fetchAuthors(),
    admin.fetchBrands(),
  ]);
});

function resetForm() {
  form.value = {};
  selectedAuthors.value = [];
  newAuthorInput.value = "";
  imageFile.value = null;
  admin.error = "";
  admin.message = "";
}

function openEditor(book: any) {
  resetForm();
  editingId.value = book.id;

  form.value = {
    title: book.title,
    description: book.description,
    price: book.price,
    stock_quantity: book.stock_quantity,
    isbn: book.isbn,
    image_url: book.image_url,
    weight_g: book.weight_g,
    height_cm: book.height_cm,
    width_cm: book.width_cm,
    depth_cm: book.depth_cm,
    brand: book.brand?.id ?? null,
    category: book.category?.id ?? null,
  };

  selectedAuthors.value = book.authors.map((a: any) => a.id);
}

function addNew() {
  resetForm();
  editingId.value = -1;
}

function cancel() {
  resetForm();
  editingId.value = null;
}

function onImageSelect(e: Event) {
  const files = (e.target as HTMLInputElement).files;
  imageFile.value = files?.[0] ?? null;
}

async function save() {
  const fd = new FormData();

  Object.entries(form.value).forEach(([k, v]) => {
    if (v !== null && v !== "") fd.append(k, String(v));
  });

  selectedAuthors.value.forEach(id => fd.append("author_ids", String(id)));

  if (newAuthorInput.value.trim()) {
    newAuthorInput.value
      .split(",")
      .map(a => a.trim())
      .forEach(a => fd.append("new_authors", a));
  }

  if (imageFile.value) fd.append("image", imageFile.value);

  try {
    if (editingId.value === -1) {
      await admin.createBook(fd);
    } else {
      await admin.updateBook(editingId.value!, fd);
    }
    cancel();
  } catch {
    admin.error = "Failed to save book";
  }
}

async function remove(id: number) {
  if (confirm("Delete book?")) {
    await admin.deleteBook(id);
    cancel();
  }
}

let timer: any;
function onSearch() {
  if (search.value.length === 0) {
    admin.books = []
    return
  }
  const val = search.value.trim();
  const isNumeric = /^\d+$/.test(val);

  if (!isNumeric && val.length < 4) return;
  clearTimeout(timer);
  timer = setTimeout(() => {
    admin.searchQuery = search.value;
    admin.fetchBooks();
  }, 500);
}

function goBack() {
  router.push("/admin");
}
</script>

<style scoped>
.input {
  @apply border rounded bg-white p-2 shadow-sm;
}
.btn {
  @apply px-3 py-1.5 rounded-lg bg-gray-100 border border-gray-300 text-sm hover:bg-gray-200 transition;
}
</style>
