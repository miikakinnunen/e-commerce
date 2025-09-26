// src/stores/catalog.ts
import { defineStore } from "pinia";
import { 
  fetchBooks, 
  fetchFacets, 
  fetchSuggestions, 
  type Book, 
  type FacetResponse,
  type PaginatedResponse,
} from "../services/catalog";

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
  }),

  actions: {
    async loadBooks(params?: Record<string, any>) {
      this.loading = true;
      try {
        const res = await fetchBooks(params ?? this.filters);
        this.books = res.results;
        this.next = res.next;
        this.previous = res.previous;
        this.total = res.count;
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
        this.books = [...this.books, ...res.results]; // append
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
  

    async loadFacets(params?: Record<string, any>) {
      const data = await fetchFacets(params ?? this.filters);
      this.facets = data;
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
      this.filters = { ...this.filters, search: term };
    },

    setFilter(key: string, value: any) {
      if (value === null || value === undefined || value === "") {
        delete this.filters[key];
      } else {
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
