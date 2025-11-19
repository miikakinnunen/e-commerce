<template>
  <div class="login-container m-20">
    <h2 class="flex justify-center text-2xl font-bold mb-4" v-if="!auth.user">Login</h2>

    <div class="flex justify-center " v-if="!auth.user">
      
      <form class="grid grid-cols-1 gap-4" @submit.prevent="handleLogin">
        <input class="border border-gray-300 rounded w-full p-2 focus:ring-2 focus:ring-blue-500 focus:outline-none" v-model="email" type="email" placeholder="Email" required />
        <p v-if="errors.email" class="error">{{ errors.email }}</p>

        <input class="border border-gray-300 rounded w-full p-2 focus:ring-2 focus:ring-blue-500 focus:outline-none" v-model="password" type="password" placeholder="Password" required />
        <p v-if="errors.password" class="error">{{ errors.password }}</p>

        <button class=" bg-blue-600 text-white py-2 rounded hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors" type="submit">Login</button>
        <router-link class=" bg-blue-600 text-white py-2 rounded hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors text-center" type="submit" to="/reset-request">Forgot password?</router-link>
      </form>
      
      
    </div>
    <div class="divider flex justify-center m-4 font-semibold">OR</div>
    <p class="flex justify-center m-4">
    <GoogleLogin :callback="handleGoogleLogin" />
    </p>



    

    <!-- 2FA input -->
    <div v-if="auth.twoFAUserId">
      <h3>Enter 2FA Code</h3>
      <input v-model="otp" placeholder="123456" />
      <button @click="handle2FA">Verify</button>
    </div>

    <!-- Show user info if logged in -->
    <div v-if="auth.user">
      <p>User <strong>{{ auth.user.email }}</strong> logged in.</p>
      <button @click="handleLogout">Logout</button>
      <button @click="backToMain">Back to Main Page</button>


      <div v-if="auth.user.is_2fa_enabled">
        <p><strong>2FA Currently Enabled</strong></p>
        <button v-if="!qrCode" @click="handleShow2FA">Show QR code</button>
        <button @click="handleDisable2FA">Disable 2FA</button>
        <p>{{ twofamessage }}</p>
        <div v-if="qrCode">
        
          <img :src="'data:image/png;base64,' + qrCode" alt="2FA QR Code" />
        </div>
      </div>
      <div v-else>
        <p><strong>2FA Currently Disabled</strong></p>
        <button @click="handleShow2FA">Enable</button>
      </div>
    </div>

    <!-- Feedback messages -->
    <p v-if="error" class="error">{{ error }}</p>
    <p v-if="success" class="success">{{ success }}</p>

    <!-- 2FA status change -->
     
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, reactive } from "vue";
import { useAuthStore } from "../stores/auth";
import { GoogleLogin } from "vue3-google-login";
import { useRouter } from "vue-router";
import { useCartStore } from "../stores/cart";


const auth = useAuthStore();
const cart = useCartStore();
const router = useRouter();

const email = ref("");
const password = ref("");

const error = ref("");
const success = ref("");
// 2FA
const otp = ref("");
const twofamessage = ref("");
const qrCode = ref("");


// On page load, initialize auth (refresh token if cookie exists)
onMounted(async () => {
  await auth.initializeAuth();
});

const errors = reactive<{ email?: string; password?: string }>({});

function backToMain() {
  router.push("/")
}

function validate() {
  errors.email = "";
  errors.password = "";

  if (!email.value) {
    errors.email = "Email is required";
  } else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email.value)) {
    errors.email = "Invalid email format";
  }

  if (!password.value) {
    errors.password = "Password is required";
  } else if (password.value.length < 8) {
    errors.password = "Password must be at least 8 characters";
  }

  return !errors.email && !errors.password;
}

// Login action
const handleLogin = async () => {
  if (!validate()) return;
  error.value = "";
  success.value = "";
  try {
    const result = await auth.login(email.value, password.value);

    if (result.twoFARequired) {
      success.value = "2FA is required. Please check your authenticator app.";
    } else {
      success.value = `Login successful! Welcome ${auth.user?.email}`;
      // Clear form
      email.value = "";
      password.value = "";

      cart.cartloaded = false
      router.push("/");
    }
  } catch (err: any) {
    error.value = err.response?.data?.detail || err.response?.data?.error || err.message || "Login failed.";
  }
};

async function handleGoogleLogin(response: any) {
  error.value = "";
  success.value = "";
  try {
    const idToken = response.credential;
    const result = await auth.loginWithGoogle(idToken);
    if (result.twoFARequired) {
      success.value = "2FA is required. Please check your authenticator app.";
    } else {
      success.value = `Login successful! Welcome ${auth.user?.email}`;
      // Clear form
      email.value = "";
      password.value = "";
      cart.cartloaded = false
      router.push("/");
    }
  } catch (err) {
    console.error("Google login failed", err);
  }
}

// Enable 2FA
const handleShow2FA = async () => {
  //error.value = "";
  //success.value = "";
  try {
    const response = await auth.enable2FA();
    qrCode.value = response.qr_code;
    twofamessage.value = response.message;
  } catch (err: any) {
    error.value = err.response?.data?.detail || err.response?.data?.error || err.message || "2FA request error";
  }
}

// Disable 2FA
const handleDisable2FA = async () => {
  error.value = "";
  success.value = "";
  try {
    const response = await auth.disable2FA();
    
    twofamessage.value = response.message;
    qrCode.value = "";
  } catch (err: any) {
    error.value = err.response?.data?.detail || err.response?.data?.error || err.message || "2FA disable error";
  }
}

// 2FA verification
const handle2FA = async () => {
  error.value = "";
  success.value = "";
  try {
    await auth.verify2FA(otp.value);
    success.value = `2FA successful! Welcome ${auth.user?.email}`;
    otp.value = "";

    router.push("/");
  } catch (err: any) {
    console.log(err)
    error.value = err.response?.data?.error || err.error || err.message || "Invalid OTP";
  }
};

// Logout
const handleLogout = async () => {
  await auth.logout();
  success.value = "Logged out successfully.";
};
</script>

<style scoped>
.error {
  color: red;
}
.success {
  color: green;
}
</style>
