// src/stores/order.ts
import { defineStore } from "pinia";
import { cancelOrder, createOrder, checkPendingOrder, getShippingOptions, getOrders, type OrderData } from "../services/order";
import type { PastOrder } from "../services/order";

export const useOrderStore = defineStore("order", {
  state: () => ({
    order: null as any,
    pastOrders: [] as PastOrder[],
    loading: false,
    error: null as string | null,
    message: null as string | null,

    shippingOptions: [] as any[],
    shippingOptionsLoading: false,
    selectedShippingOption: null as any | null, 
    stripe_secret: null as string | null,
  }),

  getters: {
    shippingPrice: (state) => state.selectedShippingOption?.price || 0,
  },

  actions: {
    async clearOrderStoreState() {
      this.order = null as any;
      this.selectedShippingOption = null as any | null;
      this.stripe_secret = null as string | null;
      this.pastOrders = [];
    },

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

        setTimeout(() => {
          if (this.order?.id === order_id) {
            this.order = null as any;
          }
        }, 15000);
      } else {
        this.order = null as any
      }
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
        const payload = { ...data, shipping_option_id: this.selectedShippingOption?.id };
        const response = await createOrder(payload);
        this.order = response;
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
      } catch {
        this.error = "Failed to fetch orders.";
      } finally {
        this.loading = false;
      }
    },
  },
});
