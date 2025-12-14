<template>
  <div class="p-6 max-w-4xl mx-auto">

    <h1 class="text-2xl font-bold mb-6">Order Management</h1>

    <button
      @click="goBack"
      class="mb-4 px-3 py-1.5 rounded-lg bg-gray-100 border border-gray-300 text-sm hover:bg-gray-200 transition"
    >
      ← Back
    </button>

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
        <p class="text-gray-600 text-sm">Created: {{ admin.order.created_at ? new Date(admin.order.created_at).toLocaleDateString() : 'N/A' }}</p>
      </div>

      <!-- STATUS + TRACKING -->
      <div class="grid md:grid-cols-2 gap-4">
        <!-- STATUS -->
        <div>
          <label class="block font-semibold text-sm mb-1">Status</label>
          <select
            v-model="status"
            class="w-full p-2 border rounded border-gray-300 focus:outline-none focus:ring-1 focus:ring-blue-500"
          >
            <option value="pending">Pending</option>
            <option value="paid">Payment Received</option>"
            <option value="processed">Processed</option>
            <option value="shipped">Shipped</option>
            <option value="delivered">Delivered</option>
            <option value="cancelled">Cancelled</option>
            <option value="refunded">Refunded</option>
          </select>
        </div>

        <!-- TRACKING -->
        <div>
          <label class="block font-semibold text-sm mb-1">Tracking Number</label>
          <input
            v-model="tracking"
            class="w-full p-2 border rounded border-gray-300 focus:outline-none focus:ring-1 focus:ring-blue-500"
            placeholder="Optional"
          />
        </div>
      </div>

      <button
      @click="updateOrder"
      class="mb-4 px-3 py-1.5 rounded-lg bg-gray-100 border border-gray-300 text-sm hover:bg-gray-200 transition"
    >
      Update Status & Tracking
    </button>

    <p v-if="admin.error" class="text-red-600 mb-4 font-extrabold">{{ admin.error }}</p>
    <p v-if="admin.message" class="text-green-600 mb-4 font-extrabold">{{ admin.message }}</p>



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

      <p class="text-md font-semibold text-gray-700 mt-2">Order Cancellation:</p>
        <div class="flex text-sm justify-between text-gray-600 border-l-2 border-indigo-200 pl-3 mt-1">
          <span v-if="admin.order.status === 'pending' || admin.order.status === 'paid'">
            Order that has not been processed yet, can be canceled and refunded.
          </span>
          
          <span v-else>
            Order that is already processed, but not returned cannot be canceled.
          </span>
          <span v-if="admin.order.status === 'shipped'">
            Shipped order that has been returned can be fully canceled and refunded.
          </span>
          <button v-if="(admin.order.status === 'pending' || admin.order.status === 'paid' || admin.order.status === 'shipped')"
            @click="cancelOrder(admin.order.id)"
            class="bg-red-500 hover:bg-red-600 text-white font-semibold py-1 px-3 rounded-lg text-xs transition duration-150">
            Cancel Order
          </button>          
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
import router from "../../router";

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


function goBack() {
  router.push("/admin")
}

async function cancelOrder(id: number) {
  let proceed = true;
  let confirmMessage = "Are you sure you want to fully cancel and refund this order?"
  if (admin.order?.status === 'shipped') {
    confirmMessage = "To cancel already shipped order, are you sure the items are returned?"
  } 

  proceed = window.confirm(confirmMessage);

  if (proceed) {
     status.value = await admin.cancelOrder(id)
      
  } else {
    admin.displayError("Cancelation aborted.")
  }

}

async function updateOrder() {
  if (!admin.order) return;
  if (admin.order.status == "refunded") {
    admin.displayError("Cannot change status for orders that are already fully refunded")
    status.value = "refunded"
  } else {
    const payload = {
      status: status.value,
      tracking_number: tracking.value
    }
    await admin.updateOrder(admin.order.id, payload)
  }
}

</script>
