import api from "./api";

export interface AdminCategory {
  id: number;
  name: string;
  description: string | null;
}

export interface AdminCategoryPayload {
  name: string;
  description?: string | null;
}

export interface AdminBook {
  id: number;
  title: string;
  description: string;
  price: number;
  stock_quantity: number;
  isbn: string;
  image_url: string;
  weight_g: number;
  height_cm: number;
  width_cm: number;
  depth_cm: number;

  brand: number | null;
  category: number | null;

  authors: { id: number; name: string }[];
}

export interface AdminBookPayload {
  title: string;
  description?: string;
  price: number;
  stock_quantity: number;
  isbn?: string;
  image_url?: string;

  weight_g: number;
  height_cm: number;
  width_cm: number;
  depth_cm: number;

  brand: number | null;
  category: number | null;

  author_ids: number[];
}

export interface OrderedItem {
  // book: {
  //   id: number;
  //   title: string;
  //   price: string;
  //   image_url: string;
  //   authors: string;

  // };
  id: number // orderitem id
  book: number; //book id
  book_title: string;
  quantity: number;
  unit_price: string;
  book_image: string | null;
  subtotal: number;
  refunded_qty: number;
}

export interface ShippingOption {
  id: number;
  name: string;
  description?: string;
  price: string;
  estimated_days: number;
}

export interface AdminShippingOptionPayload {
  name: string;
  description?: string;
  price: number;
  estimated_days: number;
}

export interface AdminOrder {
  id: number;
  first_name: string;
  last_name: string;
  user?: number;
  status: string;
  created_at: string;
  total: string;
  total_refunded: string;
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


export interface AdminOrderUpdatePayload {
  status: string;
  tracking_number: string | null;
}

export interface ItemsToRefund {
  id: number;
  refund_qty: number;
}

export interface RefundItemsPayload {
  refund_items: ItemsToRefund[];
}

export interface UserAddress {
  id: number;
  address_line1?: string;
  address_line2?: string;
  city?: string;
  postal_code?: string;
  country?: string;
  phone_number?: string;
  is_default: boolean;
}

export interface AdminUserDetails {
  id: number;
  email: string;
  first_name?: string;
  last_name?: string;
  is_2fa_enabled: boolean;
  is_staff: boolean;
  is_superuser: boolean;
  date_joined: string;
  addresses?: UserAddress[];
}

export interface AdminReview {
  id: number;
  book: number;
  user: number;
  text_review: string;
  rating: number;
  helpful_count: number;
  not_helpful_count: number;
  created_at: string;
  approved: boolean;
}


export const adminUserService = {
  async fetchUser(params?: { q?: string} ): Promise<AdminUserDetails[]> {
    const res = await api.get(`/admin/users/`, { params });
    console.log("res ", res)
    return res.data
  },

  async updateUserRole(user_id: number, payload: { is_superuser: boolean }) {
  await api.patch(`/admin/users/${user_id}/`, payload);
},

async deleteUser(user_id: number) {
  await api.delete(`/admin/users/${user_id}/`);
},

 }

export const adminCategoryService = {
  async fetchAll(): Promise<AdminCategory[]> {
    const res = await api.get("/admin/categories/");
    return res.data;
  },

  async create(payload: AdminCategoryPayload): Promise<AdminCategory> {
    const res = await api.post("/admin/categories/", payload);
    return res.data;
  },

  async update(id: number, payload: AdminCategoryPayload): Promise<AdminCategory> {
    const res = await api.put(`/admin/categories/${id}/`, payload);
    return res.data;
  },

  async delete(id: number): Promise<void> {
    await api.delete(`/admin/categories/${id}/`);
  },
};

export const adminBookService = {
  async fetchAll(params?: { q?: string; page?: number }): Promise<any> {
    const res = await api.get("/admin/books/", { params });
    return res.data;
  },

  async fetchOne(id: number): Promise<AdminBook> {
    const res = await api.get(`/admin/books/${id}/`);
    return res.data;
  },

  // async create(payload: AdminBookPayload): Promise<AdminBook> {
  //   const res = await api.post("/admin/books/", payload);
  //   return res.data;
  // },

  // async update(id: number, payload: AdminBookPayload): Promise<AdminBook> {
  //   const res = await api.put(`/admin/books/${id}/`, payload);
  //   return res.data;
  // },


  async create(payload: FormData) {
    const res = await api.post("/admin/books/", payload, {
      headers: {
        "Content-Type": "multipart/form-data",
      },
    });
    return res.data;
  },

  async update(id: number, payload: FormData) {
    const res = await api.put(`/admin/books/${id}/`, payload, {
      headers: {
        "Content-Type": "multipart/form-data",
      },
    });
    return res.data;
  },

  async delete(id: number): Promise<void> {
    await api.delete(`/admin/books/${id}/`);
  },
};

export const adminOrderService = {
  async fetchOrder(id: number): Promise<AdminOrder> {
    const res = await api.get(`/admin/orders/${id}/`);
    return res.data
  },

  async updateOrder(id: number, payload: AdminOrderUpdatePayload): Promise<AdminOrder> {
    const res = await api.put(`/admin/orders/${id}/`, payload);
    return res.data
  },

  async cancelOrder(id: number) {
    const res = await api.post(`/admin/orders/${id}/cancel/`);
    return res.data
  },

  async cancelItems(id: number, payload: any) {
    const res = await api.post(`/admin/orders/${id}/cancel-items/`, payload);
    return res.data

  }
}

export const adminShippingService = {
  async fetchShippingOptions(): Promise<ShippingOption[]> {
    const res = await api.get(`/admin/shipping-options/`);
    return res.data
  },

  async createShippingOption(payload: AdminShippingOptionPayload) {
    const res = await api.post(`/admin/shipping-options/`, payload);
    return res.data
  },

  async updateShippingOption(id:number, payload: AdminShippingOptionPayload) {
    const res = await api.put(`/admin/shipping-options/${id}/`, payload)
    return res.data
  },

  async deleteShippingOption(id:number) {
    await api.delete(`/admin/shipping-options/${id}/`);
  }
}

export const adminReviewService = {
  async fetchReviews(): Promise<AdminReview[]> {
    const res = await api.get(`/admin/reviews/`)
    return res.data
  },

  async approveReview(review_id: number) {
    const payload = {
      approved: true
    }
    const res = await api.put(`/admin/reviews/${review_id}/`, payload);
    return res.data
  },

  async removeReview(review_id: number) {
    await api.delete(`/admin/reviews/${review_id}/`);
  }
}

export const adminContactService = {
  async submitContactForm(form: any) {
    const res = await api.post(`/admin/contact/`, form)
    return res.data
  } 
}
