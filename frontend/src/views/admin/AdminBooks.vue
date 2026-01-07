<template>
  <div class="p-6 max-w-4xl mx-auto">

    

    <h1 class="text-2xl font-bold mb-6">Manage Books</h1>

    <button
      @click="goBack"
      class="mb-4 px-3 py-1.5 rounded-lg bg-gray-100 border border-gray-300 text-sm hover:bg-gray-200 transition"
    >
      ← Back
    </button>

    <!-- Add New Book Button -->
    <div class="flex justify-end mb-4">
      <button @click="addNew" class="mt-8 max-w-xs justify-center px-3 py-1.5 rounded-lg bg-gray-100 border border-gray-300 text-sm hover:bg-gray-200 transition">+ New Book</button>
    </div>

    <!-- New Book Form -->
    <div v-if="expanded === -1" class="border rounded bg-gray-100 shadow mb-4 px-4 py-8">
      <h2 class="font-semibold mb-2">New Book</h2>

      <!-- TITLE -->
      <div>
        <label class="block mb-1 font-medium text-sm">Title</label>
        <input v-model="form.title" class="w-full p-2 border border-gray-300 rounded bg-white text-sm focus:outline-none focus:ring-1 focus:ring-blue-500 focus:border-blue-500 input" />
      </div>

      <!-- DESCRIPTION -->
      <div>
        <label class="block mb-1 font-medium text-sm">Description</label>
        <textarea v-model="form.description" rows="3" class="w-full p-2 border border-gray-300 rounded bg-white text-sm focus:outline-none focus:ring-1 focus:ring-blue-500 focus:border-blue-500 input"></textarea>
      </div>

      <!-- PRICE / STOCK -->
      <div class="grid md:grid-cols-2 gap-4">
        <div>
          <label class="block mb-1 font-medium text-sm">Price (€)</label>
          <input type="number" v-model.number="form.price" class="w-full p-2 border border-gray-300 rounded bg-white text-sm focus:outline-none focus:ring-1 focus:ring-blue-500 focus:border-blue-500 input" />
        </div>

        <div>
          <label class="block mb-1 font-medium text-sm">Stock</label>
          <input type="number" v-model.number="form.stock_quantity" class="w-full p-2 border border-gray-300 rounded bg-white text-sm focus:outline-none focus:ring-1 focus:ring-blue-500 focus:border-blue-500 input" />
        </div>
      </div>

      <!-- IMAGE UPLOAD -->
      <div>
        <label class="block mb-1 font-medium text-sm">Book Image</label>
        <input
          type="file"
          accept="image/*"
          @change="onImageSelect"
          class="w-full p-2 border border-gray-300 rounded bg-white text-sm"
        />
      </div>

      <!-- IMAGE -->
      <div>
        <label class="block mb-1 font-medium text-sm">Image URL</label>
        <input v-model="form.image_url" class="w-full p-2 border border-gray-300 rounded bg-white text-sm focus:outline-none focus:ring-1 focus:ring-blue-500 focus:border-blue-500 input" />
      </div>

      <!-- ISBN -->
      <div>
        <label class="block mb-1 font-medium text-sm">ISBN</label>
        <input v-model="form.isbn" class="w-full p-2 border border-gray-300 rounded bg-white text-sm focus:outline-none focus:ring-1 focus:ring-blue-500 focus:border-blue-500 input" />
      </div>

      <!-- DIMENSIONS -->
      <div class="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div>
          <label class="block mb-1 font-medium text-sm">Weight (g)</label>
          <input v-model.number="form.weight_g" type="number" class="w-full p-2 border border-gray-300 rounded bg-white text-sm focus:outline-none focus:ring-1 focus:ring-blue-500 focus:border-blue-500 input" />
        </div>
        <div>
          <label class="block mb-1 font-medium text-sm">Height (cm)</label>
          <input v-model.number="form.height_cm" type="number" class="w-full p-2 border border-gray-300 rounded bg-white text-sm focus:outline-none focus:ring-1 focus:ring-blue-500 focus:border-blue-500 input" />
        </div>
        <div>
          <label class="block mb-1 font-medium text-sm">Width (cm)</label>
          <input v-model.number="form.width_cm" type="number" class="w-full p-2 border border-gray-300 rounded bg-white text-sm focus:outline-none focus:ring-1 focus:ring-blue-500 focus:border-blue-500 input" />
        </div>
        <div>
          <label class="block mb-1 font-medium text-sm">Depth (cm)</label>
          <input v-model.number="form.depth_cm" type="number" class="w-full p-2 border border-gray-300 rounded bg-white text-sm focus:outline-none focus:ring-1 focus:ring-blue-500 focus:border-blue-500 input" />
        </div>
      </div>

      <!-- CATEGORY -->
      <div>
        <label class="block mb-1 font-medium text-sm">Category</label>
        <select v-model="form.category" class="w-1/3 p-2 border border-gray-300 rounded bg-white text-sm focus:outline-none focus:ring-1 focus:ring-blue-500 focus:border-blue-500 input">
          <option v-for="c in admin.categories" :value="c.id">
            {{ c.name }}
          </option>
        </select>
      </div>

      <!-- BRAND -->
      <div>
        <label class="block mb-1 font-medium text-sm">Brand / Publisher</label>

        <select v-model="form.brand" class="input mb-2">
          <option value="">Select existing brand</option>
          <option v-for="b in admin.brands" :value="b.id">
            {{ b.name }}
          </option>
        </select>

        <input
          v-model="form.brand_name"
          placeholder="Or type new brand name"
          class="input ml-3"
        />
      </div>


      <!-- AUTHORS (multiple) -->
      <div>
        <label class="mb-1 font-medium font-semibold text-sm">Authors</label>

        <div class="flex">
          <select v-model="selectedAuthors" multiple class="input h-32 mb-2 border shadow-md">
          <option v-for="a in admin.authors" :value="a.id">
            {{ a.name }}
          </option>
        </select>

        <input
          v-model="newAuthorInput"
          placeholder="Add new authors (comma separated)"
          class="input ml-3 h-fit w-1/2"
        />
        </div>
      </div>


      <div class="flex gap-2 mt-4">
        <button @click="save" class="mt-8 max-w-xs justify-center px-3 py-1.5 rounded-lg bg-gray-100 border border-gray-300 text-sm hover:bg-gray-200 transition">Create</button>
        <button @click="cancel" class="mt-8 max-w-xs justify-center px-3 py-1.5 rounded-lg bg-gray-100 border border-gray-300 text-sm hover:bg-gray-200 transition">Cancel</button>
      </div>
        <p v-if="admin.error" class="text-red-600 mb-4">{{ admin.error }}</p>
        <p v-if="admin.message" class="text-green-600 mb-4">{{ admin.message }}</p>
    </div>



    <!-- Search -->
    <input
      v-model="search"
      @input="onSearch"
      placeholder="Search by title, ISBN or ID…"
      class="w-full p-2 border rounded mb-4"
    />

    <!-- Book List -->
    <div class="space-y-2">
      <div
        v-for="book in admin.books"
        :key="book.id"
        class="border rounded bg-white shadow"
      >
        <button
          class="flex justify-between w-full text-left p-3 hover:bg-gray-50"
          @click="toggle(book)"
        >
          <div>
            <div class="font-semibold">{{ book.title }}</div>
            <div class="text-sm text-gray-600">
              {{ book.authors.map(a => a.name).join(", ") }}
            </div>
          </div>
          <span :class="expanded === book.id ? 'rotate-90' : ''"
            class="transition">▶</span>
        </button>

        <transition>
          <div
            v-show="expanded === book.id"
            class="p-4 border-t bg-gray-50 space-y-4"
          >

            <!-- TITLE -->
            <div>
              <label class="block mb-1 font-medium text-sm">Title</label>
              <input v-model="form.title" class="w-full p-2 border border-gray-300 rounded bg-white text-sm focus:outline-none focus:ring-1 focus:ring-blue-500 focus:border-blue-500 input" />
            </div>

            <!-- DESCRIPTION -->
            <div>
              <label class="block mb-1 font-medium text-sm">Description</label>
              <textarea v-model="form.description" rows="3" class="w-full p-2 border border-gray-300 rounded bg-white text-sm focus:outline-none focus:ring-1 focus:ring-blue-500 focus:border-blue-500 input"></textarea>
            </div>

            <!-- PRICE / STOCK -->
            <div class="grid md:grid-cols-2 gap-4">
              <div>
                <label class="block mb-1 font-medium text-sm">Price (€)</label>
                <input type="number" v-model.number="form.price" class="w-full p-2 border border-gray-300 rounded bg-white text-sm focus:outline-none focus:ring-1 focus:ring-blue-500 focus:border-blue-500 input" />
              </div>

              <div>
                <label class="block mb-1 font-medium text-sm">Stock</label>
                <input type="number" v-model.number="form.stock_quantity" class="w-full p-2 border border-gray-300 rounded bg-white text-sm focus:outline-none focus:ring-1 focus:ring-blue-500 focus:border-blue-500 input" />
              </div>
            </div>

            <div>
              <label class="block mb-1 font-medium text-sm">Book Image</label>
              <input
                type="file"
                accept="image/*"
                @change="onImageSelect"
                class="w-full p-2 border border-gray-300 rounded bg-white text-sm"
              />
            </div>
            <!-- IMAGE -->
            <div>
              <label class="block mb-1 font-medium text-sm">Image URL</label>
              <input v-model="form.image_url" class="w-full p-2 border border-gray-300 rounded bg-white text-sm focus:outline-none focus:ring-1 focus:ring-blue-500 focus:border-blue-500 input" />
            </div>

            <!-- ISBN -->
            <div>
              <label class="block mb-1 font-medium text-sm">ISBN</label>
              <input v-model="form.isbn" class="w-full p-2 border border-gray-300 rounded bg-white text-sm focus:outline-none focus:ring-1 focus:ring-blue-500 focus:border-blue-500 input" />
            </div>

            <!-- DIMENSIONS -->
            <div class="grid grid-cols-2 md:grid-cols-4 gap-4">
              <div>
                <label class="block mb-1 font-medium text-sm">Weight (g)</label>
                <input v-model.number="form.weight_g" type="number" class="w-full p-2 border border-gray-300 rounded bg-white text-sm focus:outline-none focus:ring-1 focus:ring-blue-500 focus:border-blue-500 input" />
              </div>
              <div>
                <label class="block mb-1 font-medium text-sm">Height (cm)</label>
                <input v-model.number="form.height_cm" type="number" class="w-full p-2 border border-gray-300 rounded bg-white text-sm focus:outline-none focus:ring-1 focus:ring-blue-500 focus:border-blue-500 input" />
              </div>
              <div>
                <label class="block mb-1 font-medium text-sm">Width (cm)</label>
                <input v-model.number="form.width_cm" type="number" class="w-full p-2 border border-gray-300 rounded bg-white text-sm focus:outline-none focus:ring-1 focus:ring-blue-500 focus:border-blue-500 input" />
              </div>
              <div>
                <label class="block mb-1 font-medium text-sm">Depth (cm)</label>
                <input v-model.number="form.depth_cm" type="number" class="w-full p-2 border border-gray-300 rounded bg-white text-sm focus:outline-none focus:ring-1 focus:ring-blue-500 focus:border-blue-500 input" />
              </div>
            </div>

            <!-- CATEGORY -->
            <div>
              <label class="block mb-1 font-medium text-sm">Category</label>
              <select v-model="form.category" class="w-1/3 p-2 border border-gray-300 rounded bg-white text-sm focus:outline-none focus:ring-1 focus:ring-blue-500 focus:border-blue-500 input">
                <option v-for="c in admin.categories" :value="c.id">
                  {{ c.name }}
                </option>
              </select>
            </div>

            <!-- BRAND -->
            <div>
              <label class="block mb-1 font-medium text-sm">Brand / Publisher</label>

              <select v-model="form.brand" class="input mb-2">
                <option value="">Select existing brand</option>
                <option v-for="b in admin.brands" :value="b.id">
                  {{ b.name }}
                </option>
              </select>

              <input
                v-model="form.brand_name"
                placeholder="Or type new brand name"
                class="input ml-3"
              />
            </div>

            <!-- AUTHORS (multiple) -->
            <div>
              <label class="mb-1 font-semibold text-sm">Authors</label>

              <div class="flex">
                <select v-model="selectedAuthors" multiple class="input h-32 mb-2 border shadow-md">
                <option v-for="a in admin.authors" :value="a.id">
                  {{ a.name }}
                </option>
              </select>

              <input
                v-model="newAuthorInput"
                placeholder="Add new authors (comma separated)"
                class="input ml-3 w-1/2 h-fit"
              />
              </div>
            </div>

            <div class="flex gap-2 mt-4">
              <button @click="save" class="mt-8 max-w-xs justify-center px-3 py-1.5 rounded-lg bg-gray-100 border border-gray-300 text-sm hover:bg-gray-200 transition">Save</button>
              <button @click="remove(book.id)" class="mt-8 max-w-xs justify-center px-3 py-1.5 rounded-lg bg-gray-100 border border-gray-300 text-sm hover:bg-gray-200 transition">Delete</button>
              <button @click="cancel" class="mt-8 max-w-xs justify-center px-3 py-1.5 rounded-lg bg-gray-100 border border-gray-300 text-sm hover:bg-gray-200 transition">Cancel</button>
            </div>

          </div>
        </transition>
      </div>
    </div>

  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from "vue";
import { useAdminStore } from "../../stores/admin";
import router from "../../router"

const admin = useAdminStore();

const expanded = ref<number | null>(null);
const search = ref("");

const form = ref<any>({});
const selectedAuthors = ref<number[]>([]);
const newAuthorInput = ref("");


onMounted(async () => {
  await Promise.all([
    admin.books = [],
    admin.searchQuery = "",
    admin.fetchCategories(),
    admin.fetchAuthors(),
    admin.fetchBrands(),
    //admin.fetchBooks(),
  ]);
    
});

const imageFile = ref<File | null>(null);

function onImageSelect(e: Event) {
  const files = (e.target as HTMLInputElement).files;
  imageFile.value = files && files.length ? files[0] : null;
}

// open editor
function toggle(book: any) {
  if (expanded.value === book.id) {
    expanded.value = null;
    return;
  }

  expanded.value = book.id;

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
    brand: book.brand.id,
    category: book.category.id,
  };
  
  selectedAuthors.value = book.authors.map((a: { id: any; }) => a.id);
}

function cancel() {
  expanded.value = null;
}

// async function save() {

//   const payload = {
//     ...form.value,
//     author_ids: selectedAuthors.value, // many-to-many
//   };

//   if (
//     !payload.title ||
//     !payload.price || 
//     !payload.stock_quantity ||
//     !payload.weight_g ||
//     !payload.height_cm ||
//     !payload.width_cm ||
//     !payload.category
//   ) {
//     admin.error = "Fill out all required fields"
//     return
//   }

//   try {
//     if (expanded.value === -1) {
//       // CREATE
//       await admin.createBook(payload);
//     } else {
//       // UPDATE
//       await admin.updateBook(Number(expanded.value), payload);
//     }
//     expanded.value = null;
//     await admin.fetchBooks(); // refresh list
//   } catch (err) {
//     console.error("Failed to save book", err);
//   }
// }

async function save() {
  const fd = new FormData();

  Object.entries(form.value).forEach(([key, value]) => {
    if (value !== null && value !== "") {
      if (value instanceof File) {
        fd.append(key, value);
      } else {
        fd.append(key, String(value));
      }
    }
  });

  selectedAuthors.value.forEach(id => {
    fd.append("author_ids", String(id));
  });

  if (newAuthorInput.value.trim()) {
    newAuthorInput.value
      .split(",")
      .map(a => a.trim())
      .forEach(a => fd.append("new_authors", a));
  }

  if (imageFile.value) {
    fd.append("image", imageFile.value);
  }

  try {
    if (expanded.value === -1) {
      await admin.createBook(fd);
    } else {
      await admin.updateBook(Number(expanded.value), fd);
    }

    expanded.value = null;
    imageFile.value = null;
    if (newAuthorInput.value.trim()) {
      await admin.fetchAuthors();
    }
    newAuthorInput.value = "";
    //await admin.fetchBooks();
    
  } catch (err) {
    admin.error = "Failed to save book";
  }
}


async function remove(id: number) {
  if (confirm("Delete book?")) {
    await admin.deleteBook(id);
  }
}

async function addNew() {
  await Promise.all([
    admin.fetchCategories(),
    admin.fetchAuthors(),
    admin.fetchBrands(),
  ]);
  expanded.value = -1; // special ID for new book
  form.value = {
    title: "",
    description: "",
    price: 0,
    stock_quantity: 0,
    isbn: "",
    image_url: "",
    weight_g: 0,
    height_cm: 0,
    width_cm: 0,
    depth_cm: 0,
    brand: null,
    category: null,
  };
  selectedAuthors.value = [];
}


function goBack() {
  router.push("/admin")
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
</script>

<style scoped>
  .input {
    @apply border shadow-md bg-white p-2
  }

  .block {
    @apply font-semibold mt-4
  }
</style>
