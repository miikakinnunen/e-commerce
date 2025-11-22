// src/services/order.ts
import api from "./api"; 
import type { Book } from "./catalog.ts"

export interface OrderData {
  email: string;
  first_name: string;
  last_name: string;
  shipping_option_id: number | null;
  shipping_address: {
    address_line1: string;
    address_line2?: string;
    postal_code: string;
    city: string;
    country: string;
    phone_number: string;
  };
}

export interface ShippingOption {
  id: number;
  name: string;
  description: string;
  price: string;
  estimated_days: number;
}

export interface OrderedItem {
  book: {
    id: number;
    title: string;
    price: string;
    image_url: string;
    authors: string;
    
  };
  book_title: string;
  quantity: number;
  unit_price: string;
}

export interface PastOrder {
  id: number;
  status: string; 
  created_at: string;
  total: string;
  shipping_option: ShippingOption;
  items: OrderedItem[];
  tracking_number: string | null;
  shipping_address: {
    address_line1: string;
    address_line2: string | null;
    city: string;
    country: string;
    postal_code: string;
  }
}

export async function getOrders(filters?: { status?: string; from?: string; to?: string }) {
  const params = new URLSearchParams();

  if (filters?.status) params.append("status", filters.status);
  if (filters?.from) params.append("from", filters.from);
  if (filters?.to) params.append("to", filters.to);

  const res = await api.get<PastOrder[]>(`/orders/?${params.toString()}`, { withCredentials: true });
  return res.data;
}


export async function getShippingOptions() {
  const res = await api.get<ShippingOption[]>("/orders/shipping-options/");
  return res.data;
}

export async function createOrder(orderData: OrderData) {
  const response = await api.post("/orders/", orderData);
  return response.data;
}

export async function cancelOrder(id: number) {
  const response = await api.post(`/orders/${id}/cancel/`, { withCredentials: true });
  return response.data
}

export async function checkPendingOrder() {
  const response = await api.get(`/orders/pending-order/`);
  return response.data
}