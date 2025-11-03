// src/stores/order.ts
import { defineStore } from "pinia";
import { createOrder, getShippingOptions, type OrderData } from "../services/order";

export const useOrderStore = defineStore("order", {
  state: () => ({
    order: null as any,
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
  },
});
