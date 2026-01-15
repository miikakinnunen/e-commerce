<template>
  <main class="max-w-7xl mx-auto p-4 sm:p-6 bg-gray-50 min-h-screen">
    <header class="flex items-center mb-8 border-b pb-2">
      <h1 class="text-3xl font-bold text-gray-800">
        My Orders
      </h1>

      <button
        @click="goBack"
        aria-label="Go back to homepage"
        class="px-3 py-1.5 rounded-lg bg-gray-100 border border-gray-300 text-sm hover:bg-gray-200 transition ml-5"
      >
        ← Back
      </button>
    </header>

    <div class="flex flex-col lg:flex-row gap-8">
      <!-- FILTERS -->
      <aside
        class="lg:w-1/4 p-4 bg-white shadow-lg rounded-xl h-fit border border-gray-100"
        aria-labelledby="filter-heading"
      >
        <h2
          id="filter-heading"
          class="text-lg font-semibold text-gray-700 mb-4 border-b pb-2"
        >
          Filter Orders
        </h2>

        <label for="status-select" class="block text-sm font-medium text-gray-700 mb-1">
          Status
        </label>
        <select
          id="status-select"
          v-model="selectedStatus"
          class="block w-full pl-3 pr-10 py-2 text-base border-gray-300 rounded-lg shadow-sm mb-4"
        >
          <option value="">All statuses</option>
          <option value="pending">Pending</option>
          <option value="paid">Paid</option>
          <option value="processed">Processed</option>
          <option value="shipped">Shipped</option>
          <option value="canceled">Canceled</option>
          <option value="refunded">Refunded</option>
        </select>

        <label class="block text-sm font-medium text-gray-700 mb-1">
          From Date
        </label>
        <VueDatePicker
          v-model="dateFrom"
          aria-label="Filter orders from date"
          :enable-time-picker="false"
          :auto-apply="true"
          class="mb-4"
        />

        <label class="block text-sm font-medium text-gray-700 mb-1">
          To Date
        </label>
        <VueDatePicker
          v-model="dateTo"
          aria-label="Filter orders to date"
          :enable-time-picker="false"
          :auto-apply="true"
          class="mb-6"
        />

        <button
          @click="applyFilters"
          class="w-full bg-indigo-600 hover:bg-indigo-700 text-white font-semibold py-2 px-4 rounded-lg shadow-md transition"
        >
          Apply Filters
        </button>
      </aside>

      <!-- ORDERS -->
      <section class="lg:w-3/4">
        <div
          v-if="orderStore.loading"
          role="status"
          aria-live="polite"
          class="text-center p-8 text-indigo-600 font-semibold"
        >
          Loading orders…
        </div>

        <div v-else-if="pastOrders.length" class="space-y-4">
          <article
            v-for="order in pastOrders"
            :key="order.id"
            class="bg-white shadow-md rounded-xl p-4 border border-gray-200"
          >
            <button
              @click="toggleDetails(order.id)"
              class="flex justify-between items-center w-full text-left"
              :aria-expanded="expandedOrders[order.id] === true"
              :aria-controls="`order-details-${order.id}`"
            >
              <div>
                <p class="text-lg font-bold text-gray-900">
                  Order #{{ order.id }}
                </p>
                <p class="text-sm text-gray-500">
                  Total: €{{ order.total || "N/A" }} |
                  Created: {{ order.created_at ? new Date(order.created_at).toLocaleDateString() : "N/A" }}
                </p>
              </div>

              <span
                :class="getStatusClasses(order.status)"
                :aria-label="`Order status: ${order.status}`"
              >
                {{ order.status.toUpperCase() }}
              </span>
            </button>

            <div
              v-if="expandedOrders[order.id]"
              :id="`order-details-${order.id}`"
              class="mt-4 pt-4 border-t border-gray-100"
            >
              <!-- CONTENT UNCHANGED -->
            </div>
          </article>
        </div>

        <div
          v-else
          class="text-center p-12 bg-white shadow-lg rounded-xl text-gray-500"
        >
          No orders found matching the current filters.
        </div>
      </section>
    </div>
  </main>
</template>


<script setup lang="ts">
import { useOrderStore } from "../stores/order";
import { onMounted, ref, computed, reactive } from "vue"; // <-- Import 'reactive'
import { VueDatePicker } from "@vuepic/vue-datepicker";
import "@vuepic/vue-datepicker/dist/main.css";
import router from "../router"

// --- Existing Logic ---
const orderStore = useOrderStore();
const selectedStatus = ref("");
const dateFrom = ref<Date | null>(getDate30DaysAgo());
const dateTo = ref<Date | null>(new Date());
const cancelResponses = reactive<{ [key: number]: string}>({})


// The computed property for orders remains the same
const pastOrders = computed(() => {
    // NOTE: Keep your null/undefined filter here for stability!
    if (Array.isArray(orderStore.pastOrders)) {
        return orderStore.pastOrders.filter(order => order);
    }
    return [];
});

onMounted(() => {
  if (!orderStore.pastOrders) {
    applyFilters(); // Apply default 30-day filter on mount
  }
});

function getDate30DaysAgo() {
  const date = new Date();
  date.setDate(date.getDate() - 30);
  return date;
}

function goBack() {
  router.push("/")
}

async function cancelOrder(id: number) {
  try {
    const resp = await orderStore.cancelOrder(id)
    cancelResponses[id] = "success"
    
    const orderToUpdate = orderStore.pastOrders.find(o => o.id === id);
    if (orderToUpdate) {
        orderToUpdate.status = 'canceled';
    }

  } catch (err: any) {
    console.error("Cancelation error: ", err);
    cancelResponses[id] = "error"

  }
}

function applyFilters() {
  // ... (date formatting logic remains the same)
  const formattedDateFrom = dateFrom.value ? new Date(dateFrom.value).toISOString().split("T")[0] : undefined;
  const formattedDateTo = dateTo.value ? new Date(dateTo.value).toISOString().split("T")[0] : undefined;

  orderStore.fetchOrders({
    status: selectedStatus.value || undefined,
    from: formattedDateFrom,
    to: formattedDateTo,
  });
}

// --- New Logic for Expandable Details ---

// Reactive object to track which order IDs are expanded (e.g., { 123: true, 456: false })
const expandedOrders = reactive<{ [key: number]: boolean }>({});



function toggleDetails(orderId: number) {
  // Toggle the boolean value for the given orderId
  expandedOrders[orderId] = !expandedOrders[orderId];
}

function getStatusClasses(status: string) {
  // Utility function to color the status chip dynamically
  const base = "px-3 py-1 text-xs font-semibold rounded-full";
  switch (status.toLowerCase()) {
    case 'paid':
    case 'shipped':
      return `${base} bg-green-100 text-green-800`;
    case 'processed':
      return `${base} bg-indigo-100 text-indigo-800`;
    case 'pending':
      return `${base} bg-yellow-100 text-yellow-800`;
    case 'canceled':
      return `${base} bg-red-100 text-red-800`;
    default:
      return `${base} bg-gray-100 text-gray-800`;
  }
}
</script>

<style>
.expand-enter-active,
.expand-leave-active {
  transition: all 0.3s ease-in-out;
  overflow: hidden;
}
.expand-enter-from,
.expand-leave-to {
  opacity: 0;
  max-height: 0;
  transform: translateY(-10px);
}
.expand-enter-to,
.expand-leave-from {
  opacity: 1;
  max-height: 500px; /* Use a value large enough to contain the content */
  transform: translateY(0);
}
</style>