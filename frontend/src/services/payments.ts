// src/services/payments.ts
import api from "./api";

export interface CreateIntentResponse {
  client_secret: string;
  payment_intent_id: string;
  amount: string;
  currency: string;
  order_id: number;
}

export async function createPaymentIntent(order_id: number): Promise<CreateIntentResponse> {
  const res = await api.post("/payments/create-intent/", { order_id });
  return res.data as CreateIntentResponse;
}
