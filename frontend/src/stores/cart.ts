// stores/cart.ts
import { defineStore } from "pinia";
import type { Cart } from "../services/cart";
import {
  fetchCart,
  addToCart,
  updateCartItem,
  removeCartItem,
  fetchCartSuggestions,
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
    cartloaded: false,
    error: null as string | null,
    suggestions: [],
  }),

  getters: {
    itemCount: (state) => state.cart.item_count,
    total: (state) => state.cart.total,
  },

  actions: {
    async loadCart() {
      if (this.cartloaded) return; // added to prevent duplicate loads on main page -> cart -> checkout
      this.loading = true;
      this.error = null;
      try {
        this.cart = await fetchCart();
      } catch (err: any) {
        this.error = "Failed to load cart.";
      } finally {
        this.cartloaded = true;
        this.loading = false;
      }
    },

    async addItem(book_id: number, quantity = 1) {
      this.loading = true;
      this.error = null;
      try {
        this.cart = await addToCart(book_id, quantity);
        console.log("add item: ", this.cart)
      } catch (err: any) {
        this.error = err.response?.data[0] || "Failed to add item to cart.";
        setTimeout(() => {
          this.error = null;
      }, 10000);
        console.log("ADD ERROR:", err)
      } finally {
        this.loading = false;
      }
    },

    // stores/cart.ts

    async updateItem(item_id: number, quantity: number) {
      this.loading = true;
      this.error = null;
      try {
        const updatedCart = await updateCartItem(item_id, quantity);
        console.log("UPDATED CART: ", updatedCart)
        // debug log to inspect returned value
        if (updatedCart.items) {
        updatedCart.items.sort((a: any, b: any) => 
          a.book.title.localeCompare(b.book.title)
        );
        console.log("updated items: ", updatedCart)
      }
        console.debug("updateItem response:", updatedCart);

        // mutate existing reactive cart object
        Object.assign(this.cart, updatedCart);
        console.log("updated cart ", this.cart)
      } catch (err: any) {
        this.error = err.response?.data || "Failed to update item.";
      } finally {
        this.loading = false;
      }
    },

    async removeItem(item_id: number) {
      this.loading = true;
      try {
        const updatedCart = await removeCartItem(item_id);
        console.debug("removeItem response:", updatedCart);

        // mutate existing reactive cart object
        Object.assign(this.cart, updatedCart);
      } catch (err: any) {
        this.error = "Failed to remove item.";
        console.error(err);
      } finally {
        this.loading = false;
      }
    },

    async getCartSuggestions() {
      try {
        const suggestions = await fetchCartSuggestions()
        this.suggestions = suggestions
        console.log("cart suggestions ", this.suggestions)
        return suggestions
      } catch (err: any) {
        this.error = err.response?.data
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
