// src/services/order.ts
import api from "./api"; 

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

export async function getShippingOptions() {
  const res = await api.get<ShippingOption[]>("/orders/shipping-options/");
  return res.data;
}

export async function createOrder(orderData: OrderData) {
  const response = await api.post("/orders/", orderData);
  return response.data;
}

