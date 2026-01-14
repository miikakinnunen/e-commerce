<template>
  <div class="max-w-4xl mx-auto p-6 space-y-6">
    <h1 class="text-2xl font-bold text-gray-800">
      Bulk Upload Books
    </h1>

    <!-- JSON Upload -->
    <section class="bg-white p-4 rounded-lg shadow border">
      <h2 class="font-semibold mb-2">JSON Upload</h2>

      <textarea
        v-model="jsonInput"
        rows="10"
        class="w-full border rounded p-2 font-mono text-sm"
        placeholder='Paste JSON array here...

Format example:

[
  {
    "title": "The Clockwork Orchard",
    "description": "A surreal mystery about time loops hidden inside a mechanical orchard.",
    "price": "18.50",
    "stock_quantity": 12,
    "isbn": "999-1-11-111111-1",
    "image_url": "https://localhost:8000/media/book_images/clockwork-orchard.jpg",
    "weight_g": "420",
    "height_cm": "21.0",
    "width_cm": "14.5",
    "depth_cm": "3.2",
    "category": "Speculative Fiction",
    "brand": "IronLeaf Press",
    "authors": ["Elena Frost"]
  }
]'
      />

      <button
        @click="uploadJson"
        class="mt-3 px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700"
      >
        Upload JSON
      </button>
    </section>

    <!-- CSV Upload -->
    <section class="bg-white p-4 rounded-lg shadow border">
      <h2 class="font-semibold mb-2">CSV Upload</h2>

      <input
        type="file"
        accept=".csv"
        @change="onFileChange"
      />

      <button
        @click="uploadCsv"
        class="mt-3 px-4 py-2 bg-green-600 text-white rounded hover:bg-green-700"
      >
        Upload CSV
      </button>
    </section>

    <!-- Feedback -->
    <div v-if="message" class="p-3 bg-green-50 text-green-700 rounded">
      {{ message }}
    </div>

    <div v-if="error" class="p-3 bg-red-50 text-red-700 rounded">
      {{ error }}
    </div>
  </div>
</template>


<script setup lang="ts">
import { ref } from "vue"
import api from "../../services/api"

const jsonInput = ref("")
const file = ref<File | null>(null)

const message = ref("")
const error = ref("")

async function uploadJson() {
  error.value = ""
  message.value = ""

  if (!jsonInput.value.trim()) {
    error.value = "JSON payload was empty."
    return
  }

  try {
    const payload = JSON.parse(jsonInput.value)
    if (!Array.isArray(payload) || payload.length === 0) {
      console.log("asdfa")
      throw new Error("JSON must be a non-empty array of books");
    }

    const res = await api.post(
      "/admin/bulk-upload/",
      payload
    )

    message.value = res.data.message
  } catch (err: any) {
    error.value =
      err.response?.data?.detail || err.value ||
      "Invalid JSON or upload failed"
  }
}

function onFileChange(e: Event) {
  const target = e.target as HTMLInputElement
  if (target.files?.length) {
    file.value = target.files[0]
  }
}

async function uploadCsv() {
  if (!file.value) {
    error.value = "Please select a CSV file"
    return
  }

  const formData = new FormData()
  formData.append("file", file.value)

  try {
    const res = await api.post(
      "/admin/bulk-upload/",
      formData,
      { headers: { "Content-Type": "multipart/form-data" } }
    )

    message.value = res.data.message
  } catch (err: any) {
    error.value = "CSV upload failed"
  }
}
</script>
