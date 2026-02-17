// src/stores/admin.ts
import { defineStore } from "pinia";
import { adminCategoryService, adminBookService, adminOrderService, adminUserService, adminShippingService, adminReviewService } from "../services/admin";
import type { AdminCategory, AdminCategoryPayload, AdminBook, AdminOrderUpdatePayload, AdminOrder, AdminUserDetails, ShippingOption, AdminShippingOptionPayload, AdminReview } from "../services/admin";
import api from "../services/api"




export const useAdminStore = defineStore("admin", {
  state: () => ({
    categories: [] as AdminCategory[],
    loading: false,
    error: null as string | null,
    message: null as string | null,
    refundError: null as string | null,
    refundMessage: null as string | null,
    brands: [] as { id: number; name: string }[],
    authors: [] as { id: number; name: string }[],

    books: [] as AdminBook[],
    booksLoading: false,
    booksError: null as string | null,

    users: [] as AdminUserDetails[],

    shippingOptions: [] as ShippingOption[],

    reviews: [] as AdminReview[],
    processingReview: null as number | null,

    booksPage: 1,
    booksTotalPages: 1,
    searchQuery: "",

    order: null as AdminOrder | null,
  }),

  actions: {
    async fetchCategories() {
      this.loading = true;
      this.error = null;
      try {
        this.categories = await adminCategoryService.fetchAll();
      } catch (e: any) {
        this.error = "Failed to fetch categories";
      } finally {
        this.loading = false;
      }
    },

    async createCategory(payload: AdminCategoryPayload) {
      this.loading = true;
      this.error = null;
      try {
        const newList = await adminCategoryService.create(payload);
        this.categories = newList
        this.message = "Category created successfully";
      } catch (e: any) {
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
        this.error = "Failed to delete category";
      } finally {
        this.loading = false;
      }
    },

    async fetchAuthors() {
      const res = await api.get("/admin/authors/");
      this.authors = res.data;
    },

    async fetchBrands() {
      const res = await api.get("/admin/brands/");
      this.brands = res.data;
    },

    async fetchBooks() {
      this.booksLoading = true;

      try {
        const data = await adminBookService.fetchAll({
          q: this.searchQuery,
        });
        this.books = data;
        this.booksTotalPages = data.total_pages;
      } finally {
        this.booksLoading = false;
      }
    },

    async fetchUsers() {
      try {
        const data = await adminUserService.fetchUser({
          q: this.searchQuery,
        });
        this.users = data;
      } catch (err: any) {
        this.displayError(err.response?.data?.detail || err.response?.data || "Error while fetching user")
      }
    },

    async updateUserRole(user_id: number, payload: { is_superuser: boolean, is_staff: boolean }) {
      try {
        const data = await adminUserService.updateUserRole(user_id, payload)
        this.displayMessage("Role updated successfully!");
        return data
      } catch (err: any) {
        this.displayError(err.response?.data?.detail)
        throw err
      }
    },

    async deleteUser(id: number) {
      try {
        await adminUserService.deleteUser(id);
        this.displayMessage("User deleted successfully!")
      } catch (err:any) {
        this.displayError(err.response?.data?.details || err.response?.data)
      }
    },

    async fetchOrder(id: number) {
      this.error = ""
      this.order = null
      try {
        const data = await adminOrderService.fetchOrder(id);
        this.order = data
      } catch (err: any) {
        this.displayError(err.response?.data?.detail || err.response?.data || "Error while fetching order.")
      }
    },

    async createBook(payload: any) {
        this.loading = true;
        try {
            const book = await adminBookService.create(payload);
            this.books.push(book);
            return book;
        } finally {
            this.loading = false;
        }
        },


    async updateBook(id: number, payload: any) {
      this.loading = true;
      try {
        const updated = await adminBookService.update(id, payload);
        const idx = this.books.findIndex(b => b.id === id);
        if (idx !== -1) this.books[idx] = updated;
        return updated;
      } finally {
        this.loading = false;
      }
    },

    async deleteBook(id: number) {
      await adminBookService.delete(id);
      this.books = this.books.filter(b => b.id !== id);
    },

    async updateOrder(order_id: number, payload: AdminOrderUpdatePayload) {
      try {
        const data = await adminOrderService.updateOrder(order_id, payload)
        this.displayMessage("Order updated successfully!")
      } catch(err: any) {
        this.displayError(err.response?.data[0] || "Error occured")
      }
    },

    async cancelOrder(id: number) {
      try {
        const data = await adminOrderService.cancelOrder(id)
        if (this.order && data.order) {
          this.order = data.order
          this.displayMessage(data.detail)
        }       
        return data.status
      } catch (err: any) {
        this.displayError(err.response?.data?.detail)
      }
    },

    async refundSelected(order_id: number, payload: any) {
      try {
        const data = await adminOrderService.cancelItems(order_id, payload)
        if (this.order && data.order) {
          this.order = data.order
          this.displayMessage(data.detail)
        }
        return data.status
      } catch (err: any) {
        this.displayError(err.response?.data?.detail || err)
      }
      
    },

    async fetchShippingOptions() {
      this.error = ""
      try {
        this.shippingOptions = await adminShippingService.fetchShippingOptions();
      } catch (err: any) {
        this.displayError(err.response?.data?.details || err.response?.data)
      }
    },

    async deleteShippingOption(id: number) {
      try {
        await adminShippingService.deleteShippingOption(id);
        this.displayMessage("Shipping option removed successfully!")
      } catch (err:any) {
        this.displayError(err.response?.data?.detail || err.response?.data)
      }
    },

    async createShippingOption(payload: { name:string, description:string, price:number, estimated_days:number }) {
      this.error = ""
      this.message = ""
      try {
        adminShippingService.createShippingOption(payload as AdminShippingOptionPayload);
        this.displayMessage("Shipping option added successfully!")
      } catch (err:any) {
        this.displayError(err.response?.data?.details || err.response?.data)
      }
    },

    async updateShippingOption(id:number, payload: { name:string, description:string, price:number, estimated_days:number }) {
      this.error = ""
      this.message = ""
      try {
        await adminShippingService.updateShippingOption(id, payload as AdminShippingOptionPayload);
        this.displayMessage("Shipping option updated successfully!")
        return payload
      } catch (err:any) {
        this.displayError(err.response?.data?.details || err.response?.data)
      }
    },

    async fetchReviews() {
      this.loading = true
      try {
        this.reviews = await adminReviewService.fetchReviews()
      } catch (err : any) {
        this.displayError(err.response?.data?.detail || err.response?.data)
      } finally {
        this.loading = false
      }
    },

    async approveReview(review_id: number) {
      this.processingReview = review_id
      try {

        const data = await adminReviewService.approveReview(review_id)
        const review = this.reviews.find(r => r.id === review_id);
        if (review) review.approved = true;
        this.displayMessage(`Review #${review_id} approved.`)
      } catch (err : any) {
        this.displayError(err.response?.data?.detail || err.response?.data)
      } finally {
        this.processingReview = null
      }
    },

    async disapproveReview(review_id: number) {
      this.processingReview = review_id
      try {

        const data = await adminReviewService.approveReview(review_id)
        const review = this.reviews.find(r => r.id === review_id);
        if (review) review.approved = false;
        this.displayMessage(`Review #${review_id} disapproved.`)
      } catch (err : any) {
        this.displayError(err.response?.data?.detail || err.response?.data)
      } finally {
        this.processingReview = null
      }
    },

    async removeReview(review_id: number) {
      try {
        await adminReviewService.removeReview(review_id)
        this.displayMessage(`Review #${review_id} removed.`)
        this.reviews = this.reviews.filter(r => r.id !== review_id);
      } catch (err : any) {
        this.displayError(err.response?.data?.detail || err.response?.data)
      }
    },

    displayMessage(msg: string) {
      this.message = msg;
      setTimeout(() => (this.message = null), 4000);
    },

    displayError(msg: string) {
      this.error = msg;
      setTimeout(() => (this.error = null), 6000);
    },

    displayRefundMessage(msg: string) {
      this.refundMessage = msg;
      setTimeout(() => (this.refundMessage = null), 4000);
    },

    displayRefundError(msg: string) {
      this.refundError = msg;
      setTimeout(() => (this.refundError = null), 6000);
    },
  },
});
