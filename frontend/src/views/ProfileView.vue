<template>
  <div class="max-w-3xl mx-auto p-6 space-y-10">
    <h1 class="text-3xl font-bold">My Profile</h1>

    <button
      @click="goBack"
      class="mb-4 px-3 py-1.5 rounded-lg bg-gray-100 border border-gray-300 text-sm hover:bg-gray-200 transition"
    >
      ← Back
    </button>

    <!-- ================= ADDRESS ================= -->
    <section class="border rounded p-6">
      <h2 class="text-xl font-semibold mb-4">Default Address</h2>

      <form class="grid grid-cols-1 gap-4" @submit.prevent="updateAddress">
        <input v-model="address.address_line1" placeholder="Building address e.g Maaherrantie 5" class="input" />
        <input v-model="address.address_line2" placeholder="Appartment address e.g B 23" class="input" />
        <input v-model="address.city" placeholder="City" class="input" />
        <input v-model="address.postal_code" placeholder="Postal Code" class="input" />
        <input v-model="address.country" placeholder="Country" class="input" />
        <input v-model="address.phone_number" placeholder="Phone number" class="input" />

        <button class="btn-primary">Save Address</button>
      </form>
    </section>

    <!-- ================= PASSWORD ================= -->
    <section class="border rounded p-6">
      <h2 class="text-xl font-semibold mb-4">Change Password</h2>

      <form class="grid grid-cols-1 gap-4" @submit.prevent="changePassword">
        <input v-model="passwordForm.old_password" type="password" placeholder="Current password" class="input" />
        <input v-model="passwordForm.new_password" type="password" placeholder="New password" class="input" />
        <input v-model="passwordForm.confirm_password" type="password" placeholder="Confirm new password" class="input" />

        <button class="btn-primary">Change Password</button>
      </form>
    </section>

    <!-- ================= 2FA ================= -->
    <section class="border rounded p-6">
      <h2 class="text-xl font-semibold mb-4">Two-Factor Authentication</h2>

      <div v-if="auth.user?.is_2fa_enabled">
        <p class="font-semibold mb-2">2FA is currently enabled</p>

        <button class="btn-secondary" @click="handleDisable2FA">
          Disable 2FA
        </button>
      </div>

      <div v-else>
        <p class="font-semibold mb-2">2FA is currently disabled</p>

        <button class="btn-primary" @click="handleShow2FA">
          Enable 2FA
        </button>
      </div>

      <!-- QR Code -->
      <div v-if="qrCode" class="mt-4">
        <p class="mb-2">Scan QR code and enter the OTP:</p>
        <img :src="'data:image/png;base64,' + qrCode" />
        <input v-model="otp" placeholder="123456" class="input mt-2" />
        <button class="btn-primary mt-2" @click="handleVerify2FA">Verify</button>
      </div>
    </section>

    <!-- ================= FEEDBACK ================= -->
    <p v-if="error" class="text-red-600">{{ error }}</p>
    <p v-if="success" class="text-green-600">{{ success }}</p>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from "vue";
import { useAuthStore } from "../stores/auth";
import api from "../services/api";
import { useAddressStore } from "../stores/address";
import router from "../router"

const auth = useAuthStore();
const addressStore = useAddressStore();

const error = ref("");
const success = ref("");

// ================= ADDRESS =================
const address = reactive({
  address_line1: "",
  address_line2: "",
  city: "",
  postal_code: "",
  country: "",
  phone_number: "",
});

onMounted(() => {
    console.log("USER DATA: ", auth.user)
  if (auth.user?.default_address) {
    Object.assign(address, auth.user.default_address);
  }
});

async function updateAddress() {
  error.value = "";
  success.value = "";

  try {
    await addressStore.saveAddress({
        ...address,
        is_default: true,
        skip_geoapify_check: true,
    })
    success.value = "Address updated successfully";
    if (auth.user) {
        auth.user.default_address = address
    }
  } catch (err: any) {
    error.value = err.response?.data?.detail || "Failed to update address";
  }
}

// ================= PASSWORD =================
const passwordForm = reactive({
  old_password: "",
  new_password: "",
  confirm_password: "",
});

async function changePassword() {
  error.value = "";
  success.value = "";

  if (passwordForm.new_password !== passwordForm.confirm_password) {
    error.value = "Passwords do not match";
    return;
  }

  try {
    await api.post("/users/change-password/", {
      old_password: passwordForm.old_password,
      new_password: passwordForm.new_password,
    });

    success.value = "Password changed successfully";
    passwordForm.old_password = "";
    passwordForm.new_password = "";
    passwordForm.confirm_password = "";
  } catch (err: any) {
    error.value = err.response?.data?.detail || "Password change failed";
  }
}

// ================= 2FA =================
const qrCode = ref("");
const otp = ref("");

async function handleShow2FA() {
  try {
    const res = await auth.enable2FA();
    qrCode.value = res.qr_code;
  } catch (err: any) {
    error.value = "Failed to enable 2FA";
  }
}

async function handleVerify2FA() {
  try {
    await auth.verify2FA(otp.value);
    qrCode.value = "";
    otp.value = "";
    success.value = "2FA enabled successfully";
  } catch {
    error.value = "Invalid OTP";
  }
}

function goBack() {
  router.push("/")
}


async function handleDisable2FA() {
  try {
    await auth.disable2FA();
    success.value = "2FA disabled";
  } catch {
    error.value = "Failed to disable 2FA";
  }
}
</script>

<style scoped>
.input {
  border: 1px solid #ccc;
  padding: 0.5rem;
  border-radius: 0.375rem;
}

.btn-primary {
  background: #2563eb;
  color: white;
  padding: 0.5rem;
  border-radius: 0.375rem;
}

.btn-secondary {
  background: #dc2626;
  color: white;
  padding: 0.5rem;
  border-radius: 0.375rem;
}
</style>
