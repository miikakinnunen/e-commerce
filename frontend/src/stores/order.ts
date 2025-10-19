import { defineStore } from "pinia";
import { createOrder, type OrderData } from "../services/order";

export const useOrderStore = defineStore("order", {
  state: () => ({
    order: null as any,
    loading: false,
    error: null as string | null,
  }),

  actions: {
    async placeOrder(data: OrderData) {
      this.loading = true;
      this.error = null;
      try {
        this.order = await createOrder(data);
        return this.order;
      } catch (err: any) {
        this.error = "Failed to place order.";
        throw err;
      } finally {
        this.loading = false;
      }
    },
  },
});
