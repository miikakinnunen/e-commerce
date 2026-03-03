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
      if (this.cartloaded) return; 
      this.loading = true;
      this.error = null;
      try {
        this.cart = await fetchCart();
      } catch (err: any) {
        //this.error = "Failed to load cart.";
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
      } catch (err: any) {
        this.error = err.response?.data[0] || "Failed to add item to cart.";
        setTimeout(() => {
          this.error = null;
      }, 10000);
      } finally {
        this.loading = false;
      }
    },


    async updateItem(item_id: number, quantity: number) {
      this.loading = true;
      this.error = null;
      try {
        const updatedCart = await updateCartItem(item_id, quantity);
        if (updatedCart.items) {
          updatedCart.items.sort((a: any, b: any) => 
            a.book.title.localeCompare(b.book.title)
          );
        }
        Object.assign(this.cart, updatedCart);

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
        Object.assign(this.cart, updatedCart);
      } catch (err: any) {
        this.error = "Failed to remove item.";
      } finally {
        this.loading = false;
      }
    },

    async getCartSuggestions() {
      try {
        const suggestions = await fetchCartSuggestions()
        this.suggestions = suggestions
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
        this.cartloaded = false;
    }
  },
});
