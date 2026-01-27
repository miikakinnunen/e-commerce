<template>
  <main class="flex justify-center items-start min-h-screen p-6 bg-gray-50">
    
    <div class="w-full max-w-2xl bg-white shadow-lg rounded-xl p-8 space-y-10 border border-gray-300">
      
      <header class="text-center">
        <h1 class="text-3xl font-bold text-gray-800 mb-4">My Profile</h1>

        <button
          @click="goBack"
          aria-label="Go back to homepage"
          class="mt-3 px-3 py-1.5 rounded-lg bg-gray-100 border border-gray-300 text-sm hover:bg-gray-200 transition focus-visible:ring-2 focus-visible:ring-blue-500"
        >
          ← Main Page
        </button>
      </header>

      <section aria-labelledby="address-heading" class="border-t pt-6">
        <h2 id="address-heading" class="text-xl font-semibold mb-6 text-gray-700">
          Default Address
        </h2>

        <form @submit.prevent="updateAddress" class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div class="md:col-span-2">
            <label for="addr1" class="block text-sm font-semibold mb-1 text-gray-600">Building address (e.g. Maaherrantie 5)</label>
            <input id="addr1" v-model="address.address_line1" class="border border-gray-300 rounded w-full p-2 focus:ring-2 focus:ring-blue-500 outline-none" />
          </div>

          <div class="md:col-span-2">
            <label for="addr2" class="block text-sm font-semibold mb-1 text-gray-600">Apartment address (e.g. B 23)</label>
            <input id="addr2" v-model="address.address_line2" class="border border-gray-300 rounded w-full p-2 focus:ring-2 focus:ring-blue-500 outline-none" />
          </div>

          <div>
            <label for="city" class="block text-sm font-semibold mb-1 text-gray-600">City</label>
            <input id="city" v-model="address.city" class="border border-gray-300 rounded w-full p-2 focus:ring-2 focus:ring-blue-500 outline-none" />
          </div>

          <div>
            <label for="postal" class="block text-sm font-semibold mb-1 text-gray-600">Postal Code</label>
            <input id="postal" v-model="address.postal_code" class="border border-gray-300 rounded w-full p-2 focus:ring-2 focus:ring-blue-500 outline-none" />
          </div>

          <div>
            <label for="country" class="block text-sm font-semibold mb-1 text-gray-600">Country</label>
            <input id="country" v-model="address.country" class="border border-gray-300 rounded w-full p-2 focus:ring-2 focus:ring-blue-500 outline-none" />
          </div>

          <div>
            <label for="phone" class="block text-sm font-semibold mb-1 text-gray-600">Phone number</label>
            <input id="phone" v-model="address.phone_number" class="border border-gray-300 rounded w-full p-2 focus:ring-2 focus:ring-blue-500 outline-none" />
          </div>

          <button class="md:col-span-2 bg-blue-600 text-white py-2 rounded-lg hover:bg-blue-700 transition font-semibold mt-2">
            Save Address
          </button>
        </form>
      </section>

      <section aria-labelledby="password-heading" class="border-t pt-6">
        <h2 id="password-heading" class="text-xl font-semibold mb-6 text-gray-700">
          Security Settings
        </h2>

        <form @submit.prevent="changePassword" class="grid gap-4 max-w-md mx-auto">
          <label>
            <div class="text-sm font-semibold mb-1 text-gray-600">Current password</div>
            <input type="password" v-model="passwordForm.old_password" class="border border-gray-300 rounded w-full p-2 focus:ring-2 focus:ring-blue-500 outline-none" />
          </label>

          <label>
            <div class="text-sm font-semibold mb-1 text-gray-600">New password</div>
            <input type="password" v-model="passwordForm.new_password" class="border border-gray-300 rounded w-full p-2 focus:ring-2 focus:ring-blue-500 outline-none" />
          </label>

          <label>
            <div class="text-sm font-semibold mb-1 text-gray-600">Confirm new password</div>
            <input type="password" v-model="passwordForm.confirm_password" class="border border-gray-300 rounded w-full p-2 focus:ring-2 focus:ring-blue-500 outline-none" />
          </label>

          <div v-if="auth.user?.is_2fa_enabled">
            <label>
              <div class="text-sm font-semibold mb-1 text-gray-600">2FA Code Required for Password Change</div>
              <input v-model="passwordOTP" placeholder="000000" class="border border-gray-300 rounded w-full p-2 focus:ring-2 focus:ring-blue-500 outline-none text-center tracking-widest" />
            </label>
          </div>

          <button class="bg-blue-600 text-white py-2 rounded-lg hover:bg-blue-700 transition font-semibold">
            Update Password
          </button>

          <p v-if="password_error" role="alert" class="text-red-600 text-center text-sm font-medium">{{ password_error }}</p>
          <p v-if="password_success" role="status" class="text-green-600 text-center text-sm font-medium">{{ password_success }}</p>
        </form>
      </section>

      <section aria-labelledby="twofa-heading" class="border-t pt-6 text-center">
        <h2 id="twofa-heading" class="text-xl font-semibold mb-4 text-gray-700">
          Two-Factor Authentication
        </h2>
        <div v-if="qrCode" class="space-y-4">
          <p class="text-sm text-gray-600">
            Scan this QR code with your authenticator app (e.g., Google Authenticator or Authy):
          </p>
          
          <div class="flex justify-center py-4">
            <img :src="`data:image/png;base64,${qrCode}`" alt="2FA QR Code" class="border p-2 bg-white shadow-sm" />
          </div>
        </div>
        <div v-if="auth.user?.is_2fa_enabled" class="space-y-4">
          <p class="text-green-600 font-semibold">✓ 2FA is currently enabled</p>
          <div class="max-w-xs mx-auto">
            <label for="disable-otp" class="block text-xs font-bold text-gray-500 uppercase mb-1">Confirm code to disable</label>
            <input id="disable-otp" v-model="disable2FAOTP" placeholder="000000" class="border border-gray-300 rounded w-full p-2 mb-2 text-center" />
            
            <button class="w-full bg-gray-100 text-gray-700 border border-gray-300 py-2 rounded-lg hover:bg-red-50 hover:text-red-600 hover:border-red-200 transition" @click="handleDisable2FA">
              Disable 2FA
            </button>
          </div>
        </div>

        <div v-else>
          <p class="text-gray-500 mb-4">Add an extra layer of security to your account.</p>
          <button class="bg-blue-600 text-white px-6 py-2 rounded-lg hover:bg-blue-700 transition font-semibold" @click="handleShow2FA">
            Setup 2FA
          </button>
        </div>
      </section>

      <div class="pt-4 border-t">
        <p v-if="disable2FA_error" role="alert" class="text-red-600 text-center font-bold">{{ disable2FA_error }}</p>
        <p v-if="disable2FA_success" role="status" class="text-green-600 text-center font-bold">{{ disable2FA_success }}</p>
      </div>
    </div>
  </main>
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
const password_error = ref("")
const password_success = ref("")
const success = ref("");
const passwordOTP = ref("")

const disable2FAOTP = ref("");
const disable2FA_error = ref("");
const disable2FA_success = ref("");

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
  error.value = "";
  password_error.value = "";
  disable2FA_error.value = "";
  password_success.value = "";
  disable2FA_success.value = "";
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
  password_error.value = "";
  password_success.value = "";

  if (passwordForm.new_password !== passwordForm.confirm_password) {
    password_error.value = "Passwords do not match";
    return;
  }

  if (passwordOTP.value.trim().length === 0 && auth.user?.is_2fa_enabled) {
    password_error.value = "Password change requires 2FA One time password verification"
    return
  }

  if (auth.twoFAUserId !== auth.user?.id) {
    auth.twoFAUserId = Number(auth.user?.id)
  }

  try {
    await auth.verify2FA(passwordOTP.value);
    const res = await api.post("/users/change-password/", {
      old_password: passwordForm.old_password,
      new_password: passwordForm.new_password,
      confirm_password: passwordForm.confirm_password,
    });
    password_success.value = "Password changed successfully";
    passwordForm.old_password = "";
    passwordForm.new_password = "";
    passwordForm.confirm_password = "";
    passwordOTP.value = "";
  } catch (err: any) {
    console.log(err)
    password_error.value = err.response?.data?.error || err.response?.data?.non_field_errors[0] || "Password change failed";
  }
}

// ================= 2FA =================
const qrCode = ref("");
const otp = ref("");

async function handleShow2FA() {
  disable2FA_error.value = "";
  disable2FA_success.value = "";
  try {
    const res = await auth.enable2FA();
    qrCode.value = res.qr_code;
    console.log("qrCodeValue ", qrCode.value)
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
  disable2FA_error.value = "";
  disable2FA_success.value = "";
  if (disable2FAOTP.value.trim().length === 0 && auth.user?.is_2fa_enabled) {
    disable2FA_error.value = "Please enter the 2FA One-time password, it is required for disabling 2FA"
    return
  }

  if (auth.twoFAUserId !== auth.user?.id) {
    auth.twoFAUserId = Number(auth.user?.id)
  }

  try {
    await auth.verify2FA(disable2FAOTP.value);
    await auth.disable2FA();
    disable2FA_success.value = "2FA disabled";
    disable2FAOTP.value = "";
  } catch (err:any) {
    console.log(err)
    disable2FA_error.value = err.response?.data?.error || err.response?.data?.non_field_errors[0] || "Failed to disable 2FA";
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
