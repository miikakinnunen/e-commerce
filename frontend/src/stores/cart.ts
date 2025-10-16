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
    cart: { 
        id: "", 
        user: null, 
        guest_uuid: "", 
        items: [], 
        total: "0.00", 
        item_count: 0 
    } as Cart,
    loading: false,
    error: null as string | null,
  }),

  getters: {
    itemCount: (state) => state.cart.item_count,
    total: (state) => state.cart.total,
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

    // stores/cart.ts

    async updateItem(item_id: number, quantity: number) {
      this.loading = true;
      try {
        const updatedCart = await updateCartItem(item_id, quantity);

        // ✅ patch fields instead of reassigning
        Object.assign(this.cart, updatedCart);
      } catch (err: any) {
        this.error = "Failed to update item.";
      } finally {
        this.loading = false;
      }
    },

    async removeItem(item_id: number) {
      this.loading = true;
      try {
        const updatedCart = await removeCartItem(item_id);

        // ✅ same here
        Object.assign(this.cart, updatedCart);
      } catch (err: any) {
        this.error = "Failed to remove item.";
      } finally {
        this.loading = false;
      }
    },


    async clearCart() {
      this.cart = {
            id: "", 
            user: null, 
            guest_uuid: "", 
            items: [], 
            total: "0.00", 
            item_count: 0 
        } as Cart;
    }
  },
});
