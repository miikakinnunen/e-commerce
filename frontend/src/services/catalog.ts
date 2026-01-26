// services/catalog.ts
import BookCard from "../components/BookCard.vue";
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
  images?: {
    thumbnail?: string;
    medium?: string;
    large?: string;
  }
  avg_rating: number;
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

export interface Review {
  id: number;
  rating: number;
  text_review: string;
  created_at: string;
  helpful_count: number;
  not_helpful_count: number;
  user: string;
}

export interface ReviewListResponse {
  count: number;
  is_eligible_to_review: boolean;
  next: string | null;
  previous: string | null;
  results: Review[];
}

export interface CreateReviewPayload {
  book: number;
  rating: number;
  text_review: string;
}

export interface ReviewVote {
  id: number;
  review: number;
  user: number;
  is_helpful: boolean;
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

export async function fetchReviews(bookId: number): Promise<ReviewListResponse> {
  const res = await api.get(`/books/${bookId}/reviews/`);
  return res.data;
}

export async function fetchDetails(id: number) {
  const res = await  api.get(`/books/${id}`)
  return res.data;
}

export async function submitReview(payload: CreateReviewPayload): Promise<Review> {
  console.log("API ID: ", payload.book)
  const res = await api.post(`books/${payload.book}/submit_review/`,  payload )
  return res.data
}

export async function rateReview(is_helpful: boolean, review_id: number): Promise<Review>{
  const payload = {
    "is_helpful": is_helpful
  }
  const res = await api.post(`/catalog/reviews/${review_id}/vote/`, payload)
  console.log("sending payload: ", payload)
  return res.data
}

export const loadFeaturedBooks = () => 
  api.get("/books/load_featured_books/");

export const getNewArrivals = () =>
  api.get("/books/new_arrivals/");

export const getBestSellers = () =>
  api.get("/books/best_sellers/");

export const getTopRated = () =>
  api.get("/books/top_rated/");

//   static async submitReview(payload: CreateReviewPayload): Promise<Review> {
//     const res = await fetch(`/api/reviews`, {
//       method: "POST",
//       headers: { "Content-Type": "application/json" },
//       body: JSON.stringify(payload),
//     });
//     if (!res.ok) throw new Error("Failed to submit review");

//     return await res.json();
//   }
// }