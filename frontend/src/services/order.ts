// src/services/order.ts
import api from "./api"; 

export interface OrderData {
  email: string;
  first_name: string;
  last_name: string;
  address_line1: string;
  address_line2?: string;
  postal_code: string;
  city: string;
  country: string;
}

export async function createOrder(orderData: OrderData) {
  const response = await api.post("/orders/", orderData);
  return response.data;
}
