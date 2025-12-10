// src/stores/admin.ts
import { defineStore } from "pinia";
import { adminCategoryService } from "../services/admin";
import type { AdminCategory, AdminCategoryPayload } from "../services/admin";

export const useAdminStore = defineStore("admin", {
  state: () => ({
    categories: [] as AdminCategory[],
    loading: false,
    error: null as string | null,
    message: null as string | null,
  }),

  actions: {
    async fetchCategories() {
      this.loading = true;
      this.error = null;
      try {
        this.categories = await adminCategoryService.fetchAll();
        console.log("categories: ", this.categories)
      } catch (e: any) {
        console.log("ADMIN ERROR: ", e)
        this.error = "Failed to fetch categories";
      } finally {
        this.loading = false;
      }
    },

    async createCategory(payload: AdminCategoryPayload) {
      this.loading = true;
      this.error = null;
      try {
        const newCat = await adminCategoryService.create(payload);
        this.categories.push(newCat);
        this.message = "Category created successfully";
      } catch (e: any) {
        console.log("ADMIN ERROR: ", e)
        this.error = "Failed to create category";
      } finally {
        this.loading = false;
      }
    },

    async updateCategory(id: number, payload: AdminCategoryPayload) {
      this.loading = true;
      this.error = null;
      try {
        const updated = await adminCategoryService.update(id, payload);
        const idx = this.categories.findIndex(c => c.id === id);
        if (idx !== -1) this.categories[idx] = updated;
        this.message = "Category updated";
      } catch (e: any) {
        console.log("ADMIN ERROR: ", e)
        this.error = "Failed to update category";
      } finally {
        this.loading = false;
      }
    },

    async deleteCategory(id: number) {
      this.loading = true;
      this.error = null;
      try {
        await adminCategoryService.delete(id);
        this.categories = this.categories.filter(c => c.id !== id);
        this.message = "Category deleted";
      } catch (e: any) {
        console.log("ADMIN ERROR: ", e)
        this.error = "Failed to delete category";
      } finally {
        this.loading = false;
      }
    },

    // Generic message helpers like in your Order Store
    displayMessage(msg: string) {
      this.message = msg;
      setTimeout(() => (this.message = null), 4000);
    },

    displayError(msg: string) {
      this.error = msg;
      setTimeout(() => (this.error = null), 6000);
    },
  },
});
