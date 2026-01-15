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
    <div class="mb-6">
      <label for="order-search" class="block font-semibold text-sm mb-1">
        Search by Order ID
      </label>
      <input
        id="order-search"
        v-model.number="id"
        @input="onSearch"
        type="number"
        inputmode="numeric"
        placeholder="e.g. 12345"
        class="w-full p-2 border border-gray-300 rounded
               focus-visible:ring-2 focus-visible:ring-blue-500"
      />
    </div>

    <!-- ORDER DISPLAY -->
    <div v-if="order" class="p-6 bg-white shadow rounded space-y-6">

      <!-- Order Header -->
      <div>
        <h2 class="text-xl font-semibold mb-2">Order #{{ order.id }}</h2>
        <p class="text-gray-600 text-sm">Created: {{ order.created_at ? new Date(order.created_at).toLocaleDateString() : 'N/A' }}</p>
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
            <option value="paid">Payment Received</option>
            <option value="processed">Processed</option>
            <option value="shipped">Shipped</option>
            <option value="delivered">Delivered</option>
            <option value="cancelled">Cancelled</option>
            <option value="refunded">Refunded</option>
            <option value="partially_refunded">Partially Refunded</option>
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

    <p v-if="error" class="text-red-600 mb-4 font-extrabold">{{ error }}</p>
    <p v-if="message" class="text-green-600 mb-4 font-extrabold">{{ message }}</p>



            <!-- SHIPPING ADDRESS -->
      <div class="p-4 bg-gray-50 rounded border">
        <h3 class="font-bold mb-2">Shipping Info</h3>
        <div v-if="order.user" class="text-sm font-semibold">
            User ID: {{ order.user }}
        </div>
        <p class="text-sm font-semibold">{{ order.first_name }} {{ order.last_name }}</p>
        <p class="text-sm font-semibold">{{ order.shipping_address.address_line1 }}</p>
        <p class="text-sm font-semibold" v-if="order.shipping_address.address_line2">{{ order.shipping_address.address_line2 }}</p>
        <p class="text-sm font-semibold">
          {{ order.shipping_address.postal_code }},
          {{ order.shipping_address.city }}
        </p>
        <p class="text-sm font-semibold">{{ order.shipping_address.country }}</p>
      </div>

      <!-- SHIPPING OPTION -->
      <div class="p-4 bg-gray-50 rounded border">
        <h3 class="font-bold mb-2">Shipping</h3>
        <p class="font-semibold">{{ order.shipping_option.name }}</p>
        <p class="text-sm font-semibold">{{ order.shipping_option.description }}</p>
        <p class="text-sm mt-1 font-semibold">Price: {{ order.shipping_option.price }}€</p>
        <p class="text-sm font-semibold">ETA: {{ order.shipping_option.estimated_days }} days</p>
      </div>



      <!-- ORDERED ITEMS -->
      <div>
    <h3 class="font-bold mb-2">Items</h3>

    <div
      v-for="item in order.items"
      :key="item.id"
      class="p-4 border rounded bg-gray-50 mb-2 flex items-center justify-between gap-4" 
    >
        <div class="flex-1">
            <span class="font-semibold">{{ item.book_title }}</span>
            <p class="mt-1 text-sm">
                Quantity Ordered: <strong>{{ item.quantity }}</strong>
            </p>
            <p class="mt-1 text-sm">
                Quantity Refunded: <strong>{{ item.refunded_qty }}</strong>
            </p>
            <p class="mt-1 text-sm">
                Unit Price: <strong>{{ item.unit_price }}€</strong>
            </p>
        </div>

        <div v-if="item.quantity > item.refunded_qty">
          <div class="flex items-center gap-2">
              <label class="text-sm font-semibold">Refund Qty:</label>
              <input
                  :id="`${item.id}`"
                  type="number"
                  min="0"
                  :max="item.quantity-item.refunded_qty"
                  v-model.number="refundQuantities[item.id]" 
                  class="w-16 p-2 border rounded text-center"
              />
          </div>

        </div>
        <div v-else class="text-sm font-semibold bg-green-400 p-3 border rounded-md">
          All items refunded
        </div>
    </div>
    <div>
      <button class="bg-red-500 hover:bg-red-600 text-white font-bold py-2 px-4 rounded disabled:opacity-50"
    @click="refundSelected()">Refund Selected</button>
    </div>

    <p v-if="admin.refundError" class="text-red-600 mb-4 font-extrabold">{{ admin.refundError}}</p>
    <p v-if="admin.refundMessage" class="text-green-600 mb-4 font-extrabold">{{ admin.refundMessage }}</p>

</div>

            <!-- TOTAL -->
      <div class="text-lg font-semibold">
        Total: {{ order.total }}€
      </div>
      <div class="text-lg font-semibold text-red-400">
        Total Refunded: {{ order.total_refunded }}€
      </div>

      <p class="text-md font-semibold text-gray-700 mt-2">Order Cancellation:</p>
        <div v-if="order.status === 'pending' || order.status === 'paid' || order.status === 'shipped' || order.status === 'partially_refunded'"class="flex text-sm justify-between text-gray-600 border-l-2 border-indigo-200 pl-3 mt-1">
          <span v-if="order.status === 'pending' || order.status === 'paid'">
            Order that has not been processed yet, can be canceled and refunded.
          </span>
          <span v-if="order.status === 'shipped'">
            Shipped order that has been returned can be fully canceled and refunded.
          </span>
          <span v-if="order.status === 'partially_refunded'">
            Any extra refunds to an order that is already partially refunded, needs to be handled through "Refund Selected" button.
          </span>
          <button v-if="(order.status === 'pending' || order.status === 'paid' || order.status === 'shipped')"
            @click="cancelOrder(order.id)"
            class="bg-red-500 hover:bg-red-600 text-white font-semibold py-1 px-3 rounded-lg text-xs transition duration-150">
            Cancel Order
          </button>          
        </div>
          <span v-else>
            Order that is already processed, but not returned cannot be canceled.
          </span>

    </div>

    <!-- NOT FOUND -->
    <div v-else-if="id" class="text-gray-500 mt-4">
      No order found.
    </div>

  </div>
</template>

<script setup lang="ts">
import { ref, watch, onMounted, reactive } from "vue";
import { useAdminStore } from "../../stores/admin";
import router from "../../router";
import { storeToRefs } from "pinia";
import { isTemplateExpression } from "typescript";
import { adminOrderService } from "../../services/admin";

const admin = useAdminStore();
const { order, error, message } = storeToRefs(admin)
const id = ref<number | null>(null);

const status = ref<string>("");
const tracking = ref<string | null>("");
const refunding = ref<boolean>(false)

onMounted(() => {
  admin.order = null;
  admin.error = "";
  admin.message = "";
});

let timer: any;
const refundQuantities = reactive<Record<number, number>>({});
// SEARCH ORDER BY ID
function onSearch() {
  if (!id.value || typeof id.value !== "number") return;

  clearTimeout(timer);
  timer = setTimeout(async () => {
    await admin.fetchOrder(id.value!);

    if (admin.order) {
      status.value = admin.order.status;
      tracking.value = admin.order.tracking_number;
      if (admin.order.items) {
        admin.order.items.forEach(item => {
          refundQuantities[item.id] = 0;
        })
      }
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

async function refundItem(id: number, initialQuantity: number) {
  refunding.value = true
  if (initialQuantity < refundQuantities[id]) {
    admin.displayError("Items to refund cannot exceed the current number of ordered items.")
    return
  }

  admin.cancelItem(id, initialQuantity)
}

async function refundSelected() {
  if (admin.order?.items) {
    let payload = []
    let total_qty = 0
    let total_refund_qty = 0
    for (const item of admin.order.items) {
      const remaining = item.quantity - item.refunded_qty;

      if (refundQuantities[item.id] > remaining) {
        admin.displayRefundError("Refund quantity exceeds remaining items.");
        return;
      }

      total_qty += item.quantity
      total_refund_qty += refundQuantities[item.id]
      if ((item.quantity >= refundQuantities[item.id]) && (refundQuantities[item.id] > 0)) {
                payload.push({
                  id: item.id,
                  refund_qty: refundQuantities[item.id]
                })
                
            }
    }
    if (payload.length) {
      console.log(total_qty, total_refund_qty)
      if (total_qty === total_refund_qty) {
        admin.displayRefundError("When customer has returned all items, 'Cancel Order' button should be used instead.")
        return
      }
      let proceed = true
      let confirmMessage = `Are you sure you want to refund ${total_refund_qty} items?`

      proceed = window.confirm(confirmMessage)
      if (proceed) {
        status.value = await admin.refundSelected(admin.order.id, payload)
      }
    } else {
      admin.displayRefundError("No items selected to be refuned.")
    }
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
