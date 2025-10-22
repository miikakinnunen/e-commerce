import { defineStore } from "pinia";
import { fetchUserAddresses, saveUserAddress } from "../services/address"; // Assuming this returns UserAddress[]
import type { UserAddress } from "../services/address"; // Re-using the interface defined in auth.ts (or define it here)

interface AddressState {
  addresses: UserAddress[]; // Store the array of addresses
  defaultAddress: UserAddress | null; // A computed/derived property for easy access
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
      //if (this.loaded) return;

      this.loading = true;
      this.error = null;
      try {
        const data: UserAddress[] = await fetchUserAddresses(); // Assume returns array
        this.addresses = data;
        
        // Find the default address, or use the first one if no default is marked
        this.defaultAddress =
          data.find((a) => a.is_default) || (data.length ? data[0] : null);

        console.log("Default address set:", this.defaultAddress);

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
        // Optionally reload list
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