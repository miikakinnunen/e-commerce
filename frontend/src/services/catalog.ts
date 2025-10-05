// services/catalog.ts
import api from "./api";

export interface Book {
  id: number;
  title: string;
  description: string;
  price: string; // DecimalField comes as string in DRF
  stock_quantity: number;
  isbn: string;
  image_url?: string;
  weight_g: string;
  weight_oz: string;
  height_cm: string;
  width_cm: string;
  depth_cm: string;
  dimensions_in: string;
  brand: { id: number; name: string };
  category: { id: number; name: string };
  authors: { id: number; name: string }[];
  image?: string;
}

export interface FacetResponse {
  categories: { category__id: number; category__name: string; count: number }[];
  brands: { brand__id: number; brand__name: string; count: number }[];
  price_min: number;
  price_max: number;
}

export interface SuggestionResponse {
  suggestions: string[];
}

export interface PaginatedResponse<T> {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
}

export async function fetchBooks(params?: Record<string, any>): Promise<PaginatedResponse<Book>> {
  const res = await api.get("/books/", { params });
  return res.data as PaginatedResponse<Book>;
}

export async function fetchFacets(params?: Record<string, any>): Promise<FacetResponse> {
  const res = await api.get<FacetResponse>("/books/facets/", { params });
  return res.data;
}

export async function fetchSuggestions(q: string): Promise<string[]> {
  const res = await api.get<SuggestionResponse>("/books/suggest/", { params: { q } });
  return res.data.suggestions;
}
