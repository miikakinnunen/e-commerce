// stores/cart.ts
import { defineStore } from "pinia";
import type { Cart } from "../services/cart";
import {
  fetchCart,
  addToCart,
  updateCartItem,
  removeCartItem,
} from "../services/cart";

export const useCartStore = defineStore("cart", {
  state: () => ({
    cart: null as Cart | null,
    loading: false,
    error: null as string | null,
  }),

  getters: {
    itemCount: (state) => state.cart?.item_count || 0,
    total: (state) => state.cart?.total || "0.00",
  },

  actions: {
    async loadCart() {
      this.loading = true;
      this.error = null;
      try {
        this.cart = await fetchCart();
      } catch (err: any) {
        this.error = "Failed to load cart.";
      } finally {
        this.loading = false;
      }
    },

    async addItem(book_id: number, quantity = 1) {
      this.loading = true;
      try {
        this.cart = await addToCart(book_id, quantity);
      } catch (err: any) {
        this.error = "Failed to add item.";
      } finally {
        this.loading = false;
      }
    },

    async updateItem(item_id: number, quantity: number) {
      this.loading = true;
      try {
        this.cart = await updateCartItem(item_id, quantity);
      } catch (err: any) {
        this.error = "Failed to update item.";
      } finally {
        this.loading = false;
      }
    },

    async removeItem(item_id: number) {
      this.loading = true;
      try {
        await removeCartItem(item_id);
        // re-fetch cart to sync state
        this.cart = await fetchCart();
      } catch (err: any) {
        this.error = "Failed to remove item.";
      } finally {
        this.loading = false;
      }
    },
  },
});
