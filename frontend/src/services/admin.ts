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

  async create(payload: AdminBookPayload): Promise<AdminBook> {
    const res = await api.post("/admin/books/", payload);
    return res.data;
  },

  async update(id: number, payload: AdminBookPayload): Promise<AdminBook> {
    const res = await api.put(`/admin/books/${id}/`, payload);
    return res.data;
  },

  async delete(id: number): Promise<void> {
    await api.delete(`/admin/books/${id}/`);
  },
};

