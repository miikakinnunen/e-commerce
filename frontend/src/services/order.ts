// src/services/order.ts
import api from "./api"; 

export interface OrderData {
  email: string;
  first_name: string;
  last_name: string;
  shipping_address: {
    address_line1: string;
    address_line2?: string;
    postal_code: string;
    city: string;
    country: string;
    phone_number: string;
  };
}

export async function createOrder(orderData: OrderData) {
  const response = await api.post("/orders/", orderData);
  return response.data;
}
