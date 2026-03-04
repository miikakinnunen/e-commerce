<template>
  <main class="p-6 max-w-4xl mx-auto">

    <h1 class="text-2xl font-bold mb-6 text-gray-800">Manage Books</h1>

    <button
      @click="goBack"
      class="mb-4 px-3 py-1.5 rounded-lg bg-white border border-gray-300
             text-sm hover:bg-gray-200 transition
             focus-visible:ring-2 focus-visible:ring-gray-500"
    >
      ← Back
    </button>

    <!-- ADD NEW -->
    <div class="flex justify-end mb-4">
      <button
        @click="addNew"
        class="px-3 py-1.5 rounded-lg bg-white border border-gray-300
               text-sm hover:bg-gray-200 transition
               focus-visible:ring-2 focus-visible:ring-gray-500"
      >
        + New Book
      </button>
    </div>

    <!-- CREATE / EDIT FORM -->
    <section
      v-if="editingId !== null"
      class="border rounded bg-white shadow mb-6 px-4 py-6 space-y-4"
      aria-labelledby="book-form-heading"
    >
      <h2 id="book-form-heading" class="font-semibold text-lg text-gray-800">
        {{ editingId === -1 ? "New Book" : "Edit Book" }}
      </h2>

      <!-- TITLE -->
      <div>
        <label for="book-title" class="block text-sm font-medium">
          Title
        </label>
        <input
          id="book-title"
          v-model="form.title"
          :class="['input w-full', !form.title ? 'border-red-400' : '']"
            required
          />
          <p v-if="!form.price" class="text-xs text-red-400 mt-1">
            Title is required.
          </p>
      </div>

      <!-- DESCRIPTION -->
      <div>
        <label for="book-description" class="block text-sm font-medium">
          Description
        </label>
        <textarea
          id="book-description"
          v-model="form.description"
          rows="3"
          class="input w-full"
        />
      </div>

      <!-- PRICE / STOCK -->
      <div class="grid md:grid-cols-2 gap-4">
        <div>
          <label for="book-price" class="block text-sm font-medium">
            Price (€)
          </label>
          <input
            id="book-price"
            type="number"
            v-model.number="form.price"
            :class="['input w-full', !form.price ? 'border-red-400' : '']"
            required
          />
          <p v-if="!form.price" class="text-xs text-red-400 mt-1">
            Price is required.
          </p>
        </div>

        <div>
          <label for="book-stock" class="block text-sm font-medium">
            Stock
          </label>
          <input
            id="book-stock"
            type="number"
            v-model.number="form.stock_quantity"
            class="input w-full"
          />
        </div>
      </div>

      <!-- IMAGE -->
      <div>
        <label for="book-image" class="block text-sm font-medium">
          Book Image
        </label>
        <input
          id="book-image"
          type="file"
          accept="image/*"
          @change="onImageSelect"
        />
      </div>

      <div>
        <label for="book-image-url" class="block text-sm font-medium">
          Image URL
        </label>
        <input
          id="book-image-url"
          v-model="form.image_url"
          class="input w-full"
        />
      </div>

      <!-- ISBN -->
      <div>
        <label for="book-isbn" class="block text-sm font-medium">
          ISBN
        </label>
        <input
          id="book-isbn"
          v-model="form.isbn"
          class="input w-full"
        />
      </div>

      <!-- DIMENSIONS -->
      <fieldset>
        <legend class="block text-sm font-medium mb-1">
          Dimensions
        </legend>
        <div class="grid grid-cols-2 md:grid-cols-4 gap-1">
          <input type="number" placeholder="Weight (g)" v-model.number="form.weight_g" :class="['input w-full', !form.weight_g ? 'border-red-400' : '']"
            required
          />
          <input type="number" placeholder="Height (cm)" v-model.number="form.height_cm" :class="['input w-full', !form.height_cm ? 'border-red-400' : '']"
            required
          />
          <input type="number" placeholder="Width (cm)" v-model.number="form.width_cm" :class="['input w-full', !form.width_cm ? 'border-red-400' : '']"
            required
          />
          <input type="number" placeholder="Depth (cm)" v-model.number="form.depth_cm" :class="['input w-full', !form.depth_cm ? 'border-red-400' : '']"
            required
          />
          <span v-if="(!form.weight_g || !form.height_cm || !form.width_cm || !form.depth_cm)" class="text-xs text-red-400">
            Dimensions are required
          </span>
        </div>
      </fieldset>

      <!-- CATEGORY -->
      <div>
        <label for="book-category" class="block text-sm font-medium">
          Category
        </label>
        <select id="book-category" v-model="form.category" class="input">
          <option
            v-for="c in admin.categories"
            :key="c.id"
            :value="c.id"
          >
            {{ c.name }}
          </option>
        </select>
      </div>

      <!-- BRAND -->
      <div>
        <label for="book-brand" class="block text-sm font-medium">
          Brand / Publisher
        </label>
        <select id="book-brand" v-model="form.brand" class="input mb-2">
          <option value="">Select existing brand</option>
          <option
            v-for="b in admin.brands"
            :key="b.id"
            :value="b.id"
          >
            {{ b.name }}
          </option>
        </select>

        <label for="book-brand-new" class="sr-only">
          New brand
        </label>
        <input
          id="book-brand-new"
          v-model="form.brand_name"
          placeholder="Or add new brand"
          class="input w-full"
        />
      </div>

      <!-- AUTHORS -->
      <div>
        <label class="block text-sm font-medium mb-1">
          Authors
        </label>
        <div class="flex gap-3">
          <select
            multiple
            v-model="selectedAuthors"
            class="input h-32 w-1/2"
          >
            <option
              v-for="a in admin.authors"
              :key="a.id"
              :value="a.id"
            >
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

      <!-- ACTIONS -->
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

      <p v-if="admin.error" role="alert" class="text-red-600">
        {{ admin.error }}
      </p>

      <p v-if="admin.message" role="status" class="text-green-600">
        {{ admin.message }}
      </p>
    </section>

    <!-- SEARCH -->
    <div class="mb-4">
      <label for="book-search" class="block text-sm font-medium mb-1">
        Search books
      </label>
      <input
        id="book-search"
        v-model="search"
        @input="onSearch"
        placeholder="Search by title, ISBN or ID"
        class="w-full p-2 border rounded
               focus-visible:ring-2 focus-visible:ring-gray-500 focus:outline-none"
      />
    </div>

    <!-- LIST -->
    <section aria-labelledby="book-list-heading">
      <h2 id="book-list-heading" class="sr-only">
        Book list
      </h2>

      <ul class="space-y-2">
        <li
          v-for="book in admin.books"
          :key="book.id"
          class="border rounded bg-white shadow"
        >
          <button
            class="flex justify-between w-full p-3 text-left hover:bg-gray-50
                   focus-visible:ring-2 focus-visible:ring-gray-500"
            @click="openEditor(book)"
          >
            <div>
              <div class="font-semibold">{{ book.title }}</div>
              <div class="text-sm text-gray-600">
                {{ book.authors.map(a => a.name).join(", ") }}
              </div>
            </div>
            <span aria-hidden="true">▶</span>
          </button>
        </li>
      </ul>
    </section>

  </main>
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
  if (!form.value.title || !form.value.price || !form.value.weight_g || !form.value.height_cm || !form.value.width_cm || !form.value.depth_cm) {
    admin.error = "Please check all required fields."
    return
  }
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
  } catch (err: any) {
    admin.error = err.response?.data ||"Failed to save book";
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
  clearTimeout(timer);

  if (search.value.trim().length === 0) {
    admin.books = [];
    return;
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
  @apply border rounded bg-white p-2 shadow-sm
         focus:outline-none focus:ring-2 focus:ring-gray-500;
}
.btn {
  @apply px-3 py-1.5 rounded-lg bg-gray-100 border border-gray-300 text-sm hover:bg-gray-200 transition;
}
</style>
