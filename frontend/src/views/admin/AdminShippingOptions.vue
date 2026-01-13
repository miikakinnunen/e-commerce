<template>
  <div class="p-6 max-w-4xl mx-auto">
    <h1 class="text-2xl font-bold mb-6 text-gray-800">Shipping Options</h1>

    <button
      @click="goBack"
      class="mb-4 px-3 py-1.5 rounded-lg bg-gray-100 border border-gray-300 text-sm hover:bg-gray-200 transition"
    >
      ← Back
    </button>

    <!-- Add new -->
    <div class="flex justify-end mb-4">
      <button
        @click="addNew"
        class="px-4 py-2 rounded-lg bg-blue-600 text-white text-sm font-medium hover:bg-blue-700 transition"
      >
        + New Shipping Option
      </button>
    </div>

    <!-- Create form -->
    <div
      v-if="expanded === -1"
      class="mb-6 p-4 bg-white border border-gray-200 rounded-xl shadow-sm space-y-4"
    >
      <h2 class="font-semibold text-gray-700">Create Shipping Option</h2>

      <div class="grid md:grid-cols-2 gap-4">
        <div>
          <label class="label">Name</label>
          <input v-model="form.name" class="input" />
        </div>

        <div>
          <label class="label">Price (€)</label>
          <input type="number" v-model.number="form.price" class="input w-40"
                step="0.01" min="0" max="99.99" placeholder="0.00" />
        </div>
      </div>

      <div>
        <label class="label">Description</label>
        <textarea v-model="form.description" rows="2" class="input"></textarea>
      </div>

      <div>
        <label class="label">Estimated Days</label>
        <input type="number" v-model.number="form.estimated_days" min="1" class="input w-40" />
      </div>

      <div class="flex gap-2">
        <button @click="save" class="btn-primary">Create</button>
        <button @click="cancel" class="btn-gray">Cancel</button>
      </div>
        <p v-if="admin.error" class="text-red-600 mb-4 font-extrabold">{{ admin.error }}</p>
        <p v-if="admin.message" class="text-green-600 mb-4 font-extrabold">{{ admin.message }}</p>
    </div>

    <!-- List -->
    <div v-if="admin.shippingOptions?.length" class="space-y-3">
      <div
        v-for="option in admin.shippingOptions"
        :key="option.id"
        class="bg-white border border-gray-200 rounded-xl shadow-sm"
      >
        <button
          @click="toggle(option)"
          class="w-full p-4 flex justify-between items-center text-left hover:bg-gray-50 transition"
        >
          <div>
            <div class="font-medium text-gray-900">{{ option.name }}</div>
            <div class="text-sm text-gray-500">
              {{ option.price }}€ · {{ option.estimated_days }} days
            </div>
          </div>
          <span class="text-gray-400 text-xl">
            {{ expanded === option.id ? "−" : "+" }}
          </span>
        </button>

        <!-- Edit -->
        <div
          v-if="expanded === option.id"
          class="p-4 border-t bg-gray-50 space-y-4"
        >
          <div class="grid md:grid-cols-2 gap-4">
            <div>
              <label class="label">Name</label>
              <input v-model="form.name" class="input" />
            </div>

            <div>
              <label class="label">Price (€)</label>
              <input type="number" v-model.number="form.price" class="input w-40"
                step="0.01" min="0" max="99.99" placeholder="0.00" />
            </div>
          </div>

          <div>
            <label class="label">Description</label>
            <textarea v-model="form.description" rows="2" class="input"></textarea>
          </div>

          <div>
            <label class="label">Estimated Days</label>
            <input type="number" v-model.number="form.estimated_days" min="1" class="input w-40" />
          </div>

          <div class="flex gap-2 pt-2">
            <button @click="save" class="btn-primary">Save</button>
            <button
              @click="remove(option.id)"
              class="btn-danger"
            >
              Delete
            </button>
            <button @click="cancel" class="btn-gray">Cancel</button>
          </div>
          
        </div>

      </div>
      <p v-if="admin.error" class="text-red-600 mb-4 font-extrabold">{{ admin.error }}</p>
        <p v-if="admin.message" class="text-green-600 mb-4 font-extrabold">{{ admin.message }}</p>
    </div>

    <div
      v-else
      class="text-center py-16 text-gray-500 border-2 border-dashed border-gray-200 rounded-xl"
    >
      No shipping options created yet.
    </div>
  </div>
</template>


<script setup lang="ts">
import { ref, onMounted } from "vue";
import { useAdminStore } from "../../stores/admin";
import router from "../../router"

const admin = useAdminStore();

const expanded = ref<number | null>(null);

const form = ref({
  name: "",
  description: "",
  price: 0,
  estimated_days: 3,
});

onMounted(async () => {
  admin.error = "";
  admin.message = "";
  await admin.fetchShippingOptions();
});

function toggle(option: any) {
  if (expanded.value === option.id) {
    expanded.value = null;
    return;
  }

  expanded.value = option.id;
  form.value = { ...option };
}

function addNew() {
  expanded.value = -1;
  form.value = {
    name: "",
    description: "",
    price: 0,
    estimated_days: 3,
  };
}

function goBack() {
    router.push("/admin")
}
function cancel() {
  expanded.value = null;
}

async function save() {
    if (form.value.name === "") {
        admin.displayError("Name required")
        return
    }
    if (form.value.price < 0) {
      admin.displayError("Price must be >= 0");
      return;
    }

    if (form.value.estimated_days < 1) {
      admin.displayError("Estimated days must be at least 1");
      return;
    }

  try {
    if (expanded.value === -1) {
      await admin.createShippingOption(form.value);
    } else if (expanded.value !== null) {
       await admin.updateShippingOption(expanded.value, form.value);
    }

    expanded.value = null;
    await admin.fetchShippingOptions();
  } catch (err) {
    console.error("Failed to save shipping option", err);
  }
}

async function remove(id: number) {
  if (confirm("Delete this shipping option?")) {
    await admin.deleteShippingOption(id);
    await admin.fetchShippingOptions();
  }
}
</script>

<style scoped>
.input {
  @apply w-full px-3 py-2 border border-gray-300 rounded-lg bg-white
         focus:outline-none focus:ring-2 focus:ring-blue-500;
}

.label {
  @apply block text-sm font-medium text-gray-600 mb-1;
}

.btn-primary {
  @apply px-4 py-2 bg-blue-600 text-white rounded-lg text-sm font-medium
         hover:bg-blue-700 transition;
}

.btn-danger {
  @apply px-4 py-2 bg-red-100 text-red-600 border border-red-200
         rounded-lg text-sm font-medium hover:bg-red-200 transition;
}

.btn-gray {
  @apply px-4 py-2 bg-gray-100 text-gray-700 rounded-lg text-sm font-medium
         hover:bg-gray-200 transition;
}
</style>
