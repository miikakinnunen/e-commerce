<template>
  <main class="max-w-4xl mx-auto p-6 space-y-6">

    <h1 class="text-2xl font-bold text-gray-800">
      Bulk Upload Books
    </h1>

    <button
      @click="goBack"
      class="mb-4 px-4 py-2 rounded-lg bg-white border border-gray-300
             text-sm font-medium hover:bg-gray-50 transition shadow-sm
             focus-visible:ring-2 focus-visible:ring-gray-500"
    >
      ← Back
    </button>

    <!-- JSON Upload -->
    <section aria-labelledby="json-upload-heading"
             class="bg-white p-4 rounded-lg shadow border">
      <h2 id="json-upload-heading" class="font-semibold mb-2">
        JSON Upload
      </h2>

      <label for="json-input" class="sr-only">
        JSON book data
      </label>

      <textarea
        id="json-input"
        v-model="jsonInput"
        rows="10"
        class="w-full border rounded p-2 font-mono text-sm
               focus-visible:ring-2 focus-visible:ring-gray-500 focus:outline-none"
        placeholder="Paste JSON array here…"
      />

      <button
        @click="uploadJson"
        class="mt-3 px-4 py-2 bg-gray-700 text-white rounded
               hover:bg-gray-900 transition
               focus-visible:ring-2 focus-visible:ring-gray-500 focus:outline-none"
      >
        Upload JSON
      </button>
    </section>

    <!-- CSV Upload -->
    <section aria-labelledby="csv-upload-heading"
             class="bg-white p-4 rounded-lg shadow border">
      <h2 id="csv-upload-heading" class="font-semibold mb-2">
        CSV Upload
      </h2>

      <label for="csv-input" class="block text-sm font-medium mb-1">
        Select CSV file
      </label>

      <input
        id="csv-input"
        type="file"
        accept=".csv"
        @change="onFileChange"
        class="focus-visible:ring-2 focus-visible:ring-gray-500 focus:outline-none"
      />

      <button
        @click="uploadCsv"
        class="mt-3 px-4 py-2 bg-gray-700 text-white rounded
               hover:bg-gray-900 transition
               focus-visible:ring-2 focus-visible:ring-gray-500 focus:outline-none"
      >
        Upload CSV
      </button>
    </section>

    <!-- FEEDBACK -->
    <p
      v-if="message"
      role="status"
      class="p-3 bg-green-50 text-green-700 rounded"
    >
      {{ message }}
    </p>

    <p
      v-if="error"
      role="alert"
      class="p-3 bg-red-50 text-red-700 rounded"
    >
      {{ error }}
    </p>

  </main>
</template>



<script setup lang="ts">
import { ref } from "vue"
import api from "../../services/api"
import { useRouter } from "vue-router";

const router = useRouter();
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

function goBack() {
  router.push("/admin");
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
