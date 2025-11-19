// src/stores/order.ts
import { defineStore } from "pinia";
import { cancelOrder, createOrder, checkPendingOrder, getShippingOptions, getOrders, type OrderData } from "../services/order";
import type { PastOrder } from "../services/order";
// import { server } from "typescript";
// import type { Book } from "./catalog.ts"

export const useOrderStore = defineStore("order", {
  state: () => ({
    order: null as any,
    pastOrders: [] as PastOrder[],
    loading: false,
    error: null as string | null,
    message: null as string | null,

    shippingOptions: [] as any[],
    shippingOptionsLoading: false,
    selectedShippingOption: null as any | null, // full option object, not just id
    stripe_secret: null as string | null,
  }),

  getters: {
    shippingPrice: (state) => state.selectedShippingOption?.price || 0,
  },

  actions: {
    async fetchShippingOptions() {
      this.shippingOptionsLoading = true;
      this.error = null;
      try {
        this.shippingOptions = await getShippingOptions();
        if (!this.selectedShippingOption) {
          this.selectedShippingOption = this.shippingOptions[0]
        }
      } catch (err: any) {
        this.error = "Failed to fetch shipping options.";
      } finally {
        this.shippingOptionsLoading = false;
      }
    },

    selectShippingOption(option: any) {
      this.selectedShippingOption = option;
    },

    async clearOrder(timeout?: boolean) {
      if (timeout) {
        const order_id = this.order.id
        console.log("INITIATING TIMEOUT CLEAR")

        setTimeout(() => {
          if (this.order?.id === order_id) {
            this.order = null as any;
          }
        }, 15000);
      } else {
        this.order = null as any
      }
      //this.order = null as any,
      // this.loading = false,
      // this.error = null as string | null,
      this.selectedShippingOption = null as any | null,
      this.stripe_secret = null as string | null
    },

    async displayMessage(message: string) {
      this.message = message

      setTimeout(() => {
        this.message = null;
    }, 5000);
    },

    async displayError(error: string) {
      this.error = error

      setTimeout(() => {
        this.error = null;
    }, 10000);
    },

    async placeOrder(data: OrderData) {
      this.loading = true;
      this.error = null;
      try {
        // only send the ID, not the full object or price
        const payload = { ...data, shipping_option_id: this.selectedShippingOption?.id };
        console.log("PAYLOAD", payload)
        const response = await createOrder(payload);
        this.order = response;
        console.log("THIS ORDER RESPONSE: ", this.order)
        return response;
      } catch (err: any) {
        this.error = "Failed to place order.";
        throw err;
      } finally {
        this.loading = false;
      }
    },

    async cancelOrder(id: number) {
      try {
        const resp = cancelOrder(id);
        console.log("ORDER CANCELED: ", resp)
        this.clearOrder();
        return resp
      } catch {
        this.error = "Failed to cancel order.";
      }
    },

    async checkPendingOrder() {
      if (this.order) return;
      this.error = null;
      this.loading = true;
      try {
        this.order = await checkPendingOrder();
        console.log("RECEIVED EXISTING ORDER: ", this.order)
        this.message = "Existing Order Pending for Payment"
      } catch (err: any) {
        console.log("No existing order exists: ", err)
      } finally {
        this.loading = false;
      }
    },
    
    async fetchOrders(filters?: { status?: string; from?: string; to?: string }) {
      this.loading = true;
      this.error = null;
      try {
        this.pastOrders = await getOrders(filters);
        console.log("RECEIVED PAST ORDERS: ", this.pastOrders)
      } catch {
        this.error = "Failed to fetch orders.";
      } finally {
        this.loading = false;
      }
    },
  },
});
