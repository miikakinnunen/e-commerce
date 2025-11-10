// src/stores/order.ts
import { defineStore } from "pinia";
import { cancelOrder, createOrder, getShippingOptions, getOrders, type OrderData } from "../services/order";
import type { PastOrder } from "../services/order";
// import { server } from "typescript";
// import type { Book } from "./catalog.ts"

export const useOrderStore = defineStore("order", {
  state: () => ({
    order: null as any,
    pastOrders: [] as PastOrder[],
    loading: false,
    error: null as string | null,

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

    async clearOder() {
      // this.order = null as any,
      // this.loading = false,
      // this.error = null as string | null,
      this.selectedShippingOption = null as any | null,
      this.stripe_secret = null as string | null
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
        return resp
      } catch {
        this.error = "Failed to cancel order.";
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
