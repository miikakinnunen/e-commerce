import { defineStore } from "pinia";
import { fetchUserAddresses, saveUserAddress } from "../services/address"; 
import type { UserAddress } from "../services/address"; 
interface AddressState {
  addresses: UserAddress[]; 
  defaultAddress: UserAddress | null; 
  loading: boolean;
  loaded: boolean;
  error: string | null;
}

export const useAddressStore = defineStore("address", {
  state: (): AddressState => ({
    addresses: [],
    defaultAddress: null,
    loading: false,
    loaded: false,
    error: null,
  }),

  actions: {
    async loadAddress() {
      this.loading = true;
      this.error = null;
      try {
        const data: UserAddress[] = await fetchUserAddresses(); 
        this.addresses = data;
        this.defaultAddress =
          data.find((a) => a.is_default) || (data.length ? data[0] : null);
      } catch (err) {
        this.error = "Failed to load address.";
        this.addresses = [];
        this.defaultAddress = null;
      } finally {
        this.loading = false;
        this.loaded = true;
      }
    },

    async saveAddress(payload: any) {
      this.loading = true;
      try {
        const saved = await saveUserAddress(payload);
        this.loaded = false;
        await this.loadAddress();
        return saved;
      } catch (err) {
        this.error = "Failed to save address.";
        throw err;
      } finally {
        this.loading = false;
      }
    },
  },
});