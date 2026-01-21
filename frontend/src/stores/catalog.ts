// src/stores/catalog.ts
import { defineStore } from "pinia";
import { 
  fetchBooks, 
  fetchFacets, 
  fetchSuggestions,
  fetchReviews,
  submitReview,
  type Book, 
  type FacetResponse,
  fetchDetails,
  type ReviewListResponse,
  type Review,
  type CreateReviewPayload,
  type ReviewVote,
  rateReview,
} from "../services/catalog";

import { toRaw } from "vue";
import router from "../router";

interface CatalogState {
  books: Book[];
  facets: FacetResponse | null;
  total: number;
  next: string | null;
  previous: string | null;
  suggestions: string[];
  search: string;
  filters: Record<string, any>;
  loading: boolean;
  isPaginated: boolean;
  currentBook: Book | null;
  reviewResponse: ReviewListResponse | null;
  error: string;
}

export const useCatalogStore = defineStore("catalog", {
  state: (): CatalogState => ({
    books: [],
    facets: null,
    total: 0,
    next: null,
    previous: null,
    suggestions: [],
    search: "",
    filters: {},
    loading: false,
    isPaginated: false,
    currentBook: null as Book | null,
    reviewResponse: null,
    error: "",
  }),

  actions: {
    async loadBooks(params?: Record<string, any>) {
      this.loading = true;
      try {
        const res = await fetchBooks(params ?? this.filters);
        
        // 🔑 Check if the response is paginated (DRF style)
        if (Array.isArray(res.results)) {
          // --- PAGINATED DATA ---
          // res is expected to be { count: 10, next: "...", results: [...] }
          console.log("PAGINATED RESULTS: ", res.results)
          this.books = res.results.map((b) => toRaw(b));
          this.next = res.next;
          this.previous = res.previous;
          this.total = res.count;
          this.isPaginated = true
        } else if (Array.isArray(res)) {
          // --- NON-PAGINATED DATA ---
          // res is expected to be just the array of books: [...]
          console.log("NON PAGINATED RESULTS: ", res)
          this.books = res;
          this.next = null;
          this.previous = null;
          this.total = res.length; // Total is the length of the list
          this.isPaginated = false;
        } else {
          // Handle unexpected response structure if necessary
          console.error("Received unexpected response structure:", res);
          this.books = [];
          this.total = 0;
        }

      } finally {
        this.loading = false;
      }
    },

    async loadCurrentBook(id: number) {
      this.loading = true;
      try {
        const res = await fetchDetails(id)
        this.currentBook = res;
      } finally {
        this.loading = false;
      }
    },

    async loadMore() {
      if (!this.next) return;
      this.loading = true;
      try {
        const page = this.extractPage(this.next);
        const res = await fetchBooks({ ...this.filters, page });
        this.books = [
          ...this.books.map((b) => toRaw(b)),
          ...res.results.map((b) => toRaw(b)),
        ];
        this.next = res.next;
        this.previous = res.previous;
        this.total = res.count;
      } finally {
        this.loading = false;
      }
    },

    // async loadNextPage() {
    //   if (!this.next) return;
    //   this.loading = true;
    //   try {
    //     const page = this.extractPage(this.next);
    //     const res = await fetchBooks({ ...this.filters, page });
    //     this.books = [...this.books, ...res.results]; // append
    //     this.next = res.next;
    //     this.previous = res.previous;
    //     this.total = res.count;
    //   } finally {
    //     this.loading = false;
    //   }
    // },

    // async loadPreviousPage() {
    //   if (!this.previous) return;
    //   this.loading = true;
    //   try {
    //     const page = this.extractPage(this.previous);
    //     const res = await fetchBooks({ ...this.filters, page });
    //     this.books = res.results; // replace
    //     this.next = res.next;
    //     this.previous = res.previous;
    //     this.total = res.count;
    //   } finally {
    //     this.loading = false;
    //   }
    // },

    extractPage(url: string): number {
      const params = new URL(url).searchParams;
      return Number(params.get("page")) || 1;
    },
  
    async loadReviews(bookId: number) {
      try {
        console.log("CALLING REVIEWS WITH PARAMS: ", bookId)
        this.reviewResponse = await fetchReviews(bookId);
        console.log("REVIEW RESPONSE: ", this.reviewResponse)
        console.log("LOGGING LENGHT: ", this.reviewResponse.results.length)
      } catch (err: any) {
        console.log("REVIEW ERROR: ", err)
      }

    },

    async submitReview(payload: CreateReviewPayload) {
      try {
        console.log("LOGGING PAYLOAD ", payload)
        const newReview = await submitReview(payload);
        this.reviewResponse?.results.unshift(newReview);
      } catch (err: any) {
        this.error = err.message ?? "Could not submit review";
      }
    },

    async submitRateReview(is_helpful: boolean, review_id: number) {
      this.error = ""
      try {
        const updatedReview = await rateReview(is_helpful, review_id)

        let index = -1; 

        if (this.reviewResponse) { 
            index = this.reviewResponse.results.findIndex(
                (review) => review.id === review_id
            );
        }

        if (index !== -1 && this.reviewResponse) { 
            this.reviewResponse.results[index] = updatedReview; 
        }
      } catch (err: any) {
        this.error =  err.response?.data[0] || err.message || err || "Error submitting the vote"
      }
    },

    async loadFacets(params?: Record<string, any>) {
      const data = await fetchFacets(params ?? this.filters);
      this.facets = data;
      console.log("facet data: ", data)
    },

    async loadDetails(id: number) {
      const res = await fetchDetails(id);
      return res
    },

    async loadSuggestions(query: string) {
      if (!query.trim()) {
        this.suggestions = [];
        return;
      }
      const data = await fetchSuggestions(query);
      this.suggestions = data;
    },

    setSearch(term: string) {
      this.search = term;
      this.filters.page = undefined
      this.filters = { ...this.filters, search: term };
    },

    setFilter(key: string, value: any) {
      if (value === null || value === undefined || value === "") {
        delete this.filters[key];
      } else {
        this.filters.page = undefined
        this.filters = { ...this.filters, [key]: value };
      }
    },
    

    setPriceRange(min: number, max: number) {
    this.filters = { ...this.filters, price_min: min, price_max: max };
  },

    clearFilters() {
      this.filters = {};
    },
  },
});
