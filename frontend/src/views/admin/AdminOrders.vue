<template>
  <div class="p-6 max-w-4xl mx-auto">

    <h1 class="text-2xl font-bold mb-6">Order Management</h1>

    <!-- SEARCH -->
    <input
      v-model.number="id"
      @input="onSearch"
      placeholder="Search by Order ID..."
      class="w-full p-2 border border-gray-300 rounded mb-6 focus:outline-none focus:ring-1 focus:ring-blue-500"
    />

    <!-- ORDER DISPLAY -->
    <div v-if="admin.order" class="p-6 bg-white shadow rounded space-y-6">

      <!-- Order Header -->
      <div>
        <h2 class="text-xl font-semibold mb-2">Order #{{ admin.order.id }}</h2>
        <p class="text-gray-600 text-sm">Created: {{ admin.order.created_at }}</p>
      </div>

      <!-- STATUS + TRACKING -->
      <div class="grid md:grid-cols-2 gap-4">
        <!-- STATUS -->
        <div>
          <label class="block font-semibold text-sm mb-1">Status</label>
          <select
            v-model="status"
            @change="updateStatus"
            class="w-full p-2 border rounded border-gray-300 focus:outline-none focus:ring-1 focus:ring-blue-500"
          >
            <option value="pending">Pending</option>
            <option value="processing">Processing</option>
            <option value="shipped">Shipped</option>
            <option value="delivered">Delivered</option>
            <option value="cancelled">Cancelled</option>
          </select>
        </div>

        <!-- TRACKING -->
        <div>
          <label class="block font-semibold text-sm mb-1">Tracking Number</label>
          <input
            v-model="tracking"
            @blur="updateTracking"
            class="w-full p-2 border rounded border-gray-300 focus:outline-none focus:ring-1 focus:ring-blue-500"
            placeholder="Optional"
          />
        </div>
      </div>



            <!-- SHIPPING ADDRESS -->
      <div class="p-4 bg-gray-50 rounded border">
        <h3 class="font-bold mb-2">Shipping Info</h3>
        <div v-if="admin.order.user" class="text-sm font-semibold">
            User ID: {{ admin.order.user }}
        </div>
        <p class="text-sm font-semibold">{{ admin.order.first_name }} {{ admin.order.last_name }}</p>
        <p class="text-sm font-semibold">{{ admin.order.shipping_address.address_line1 }}</p>
        <p class="text-sm font-semibold" v-if="admin.order.shipping_address.address_line2">{{ admin.order.shipping_address.address_line2 }}</p>
        <p class="text-sm font-semibold">
          {{ admin.order.shipping_address.postal_code }},
          {{ admin.order.shipping_address.city }}
        </p>
        <p class="text-sm font-semibold">{{ admin.order.shipping_address.country }}</p>
      </div>

      <!-- SHIPPING OPTION -->
      <div class="p-4 bg-gray-50 rounded border">
        <h3 class="font-bold mb-2">Shipping</h3>
        <p class="font-semibold">{{ admin.order.shipping_option.name }}</p>
        <p class="text-sm font-semibold">{{ admin.order.shipping_option.description }}</p>
        <p class="text-sm mt-1 font-semibold">Price: {{ admin.order.shipping_option.price }}€</p>
        <p class="text-sm font-semibold">ETA: {{ admin.order.shipping_option.estimated_days }} days</p>
      </div>



      <!-- ORDERED ITEMS -->
      <div>
        <h3 class="font-bold mb-2">Items</h3>

        <div
          v-for="item in admin.order.items"
          :key="item.id"
          class="p-4 border rounded bg-gray-50 mb-2 flex gap-4"
        >
          <!-- Info -->
          <div class="flex-1">
            <p class="font-semibold">{{ item.book_title }}</p>
            <p class="mt-1 text-sm">
              Quantity: <strong>{{ item.quantity }}</strong>
            </p>
            <p class="text-sm">
              Price: <strong>{{ item.unit_price }}€</strong>
            </p>
          </div>
        </div>
      </div>

            <!-- TOTAL -->
      <div class="text-lg font-semibold">
        Total: €{{ admin.order.total }}
      </div>

    </div>

    <!-- NOT FOUND -->
    <div v-else-if="id" class="text-gray-500 mt-4">
      No order found.
    </div>

  </div>
</template>

<script setup lang="ts">
import { ref, watch, onMounted } from "vue";
import { useAdminStore } from "../../stores/admin";

const admin = useAdminStore();

const id = ref<number | null>(null);

const status = ref<string>("");
const tracking = ref<string | null>("");

onMounted(() => {
  admin.order = null;
  admin.error = "";
  admin.message = "";
});

let timer: any;

// SEARCH ORDER BY ID
function onSearch() {
  if (!id.value || typeof id.value !== "number") return;

  clearTimeout(timer);
  timer = setTimeout(async () => {
    await admin.fetchOrder(id.value!);

    if (admin.order) {
      status.value = admin.order.status;
      tracking.value = admin.order.tracking_number;
    }
  }, 500);
}

// UPDATE STATUS
async function updateStatus() {
  if (!admin.order) return;
  await admin.updateOrderStatus(admin.order.id, status.value);
}

// UPDATE TRACKING NUMBER
async function updateTracking() {
  if (!admin.order) return;
  await admin.updateTracking(admin.order.id, tracking.value);
}
</script>
