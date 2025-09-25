// src/stores/catalog.ts
import { defineStore } from "pinia";
import { 
  fetchBooks, 
  fetchFacets, 
  fetchSuggestions, 
  type Book, 
  type FacetResponse 
} from "../services/catalog";

interface CatalogState {
  books: Book[];
  facets: FacetResponse | null;
  suggestions: string[];
  search: string;
  filters: Record<string, any>;
  loading: boolean;
}

export const useCatalogStore = defineStore("catalog", {
  state: (): CatalogState => ({
    books: [],
    facets: null,
    suggestions: [],
    search: "",
    filters: {},
    loading: false,
  }),

  actions: {
    async loadBooks(params?: Record<string, any>) {
      this.loading = true;
      try {
        const data = await fetchBooks(params ?? this.filters);
        this.books = data;
      } finally {
        this.loading = false;
      }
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

    clearFilters() {
      this.filters = {};
    },
  },
});
