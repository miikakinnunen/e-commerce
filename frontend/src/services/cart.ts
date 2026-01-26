// services/cart.ts
import api from "./api";

export interface CartItem {
  id: number;
  book: {
    id: number;
    title: string;
    price: string;
    image?: string;
    image_url?: string;
    images?: {
      thumbnail?: string;
      medium?: string;
      large?: string;
    }
  };
  quantity: number;
  unit_price: string;
  subtotal: string;
}

export interface Cart {
  id: string;
  user: number | null;
  guest_uuid: string;
  items: CartItem[];
  total: string;
  item_count: number;
}



// --- API Calls ---

// Fetch current cart (by cookie/guest uuid)
export async function fetchCart(): Promise<Cart> {
  const res = await api.get("/cart/");
  return res.data as Cart;
}

// Add an item to the cart
export async function addToCart(book_id: number, quantity = 1): Promise<Cart> {
  const res = await api.post("/cart/add/", { book_id, quantity });
  return res.data as Cart;
}

// Update a cart item’s quantity
export async function updateCartItem(item_id: number, quantity: number): Promise<Cart> {
  const res = await api.patch(`/cart/item/${item_id}/`, { quantity });
  return res.data as Cart;
}

// Remove an item from the cart
export async function removeCartItem(item_id: number): Promise<Cart> {
  const res = await api.delete(`/cart/item/${item_id}/`);
  return res.data as Cart
}

export async function fetchCartSuggestions() {
  const res = await api.get(`/cart/suggestions/`);
  return res.data
}