import api from "./api"; 

export interface UserAddress {
    id?: number;
    address_line1?: string;
    address_line2?: string;
    city?: string;
    postal_code?: string;
    country?: string;
    phone_number?: string;
    is_default?: boolean;
}


/**
 * Fetch all user addresses (or single default if needed)
 */
export async function fetchUserAddresses(): Promise<UserAddress[]> {
  const response = await api.get("/users/addresses/");
  //return response.data.results || [];
  return response.data
}

/**
 * Save a new user address.
 * @param address UserAddress object to save
 */
export async function saveUserAddress(address: UserAddress): Promise<UserAddress> {
  const response = await api.post("/users/addresses/", address);
  return response.data;
}

/**
 * Update an existing user address.
 * @param id address ID to update
 * @param address UserAddress fields to update
 */
export async function updateUserAddress(id: number, address: Partial<UserAddress>): Promise<UserAddress> {
  const response = await api.put(`/users/addresses/${id}/`, address);
  return response.data;
}

/**
 * Delete user address
 */
export async function deleteUserAddress(id: number): Promise<void> {
  await api.delete(`/users/addresses/${id}/`);
}
