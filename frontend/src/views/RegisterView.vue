<template>
  <div class="register">
    <h2>Register</h2>
    <form @submit.prevent="handleSubmit">
      <input v-model="email" type="email" placeholder="Email" required />
      <input v-model="password" type="password" placeholder="Password" required />
      <input v-model="password2" type="password" placeholder="Confirm Password" required />
      <input v-model="firstName" placeholder="First Name (optional)" />
      <input v-model="lastName" placeholder="Last Name (optional)" />
      <!-- reCAPTCHA widget goes here -->
      <button type="submit">Sign Up</button>
    </form>

    <p v-if="error" class="error">{{ error }}</p>
    <p v-if="success" class="success">{{ success }}</p>
  </div>
</template>

<!--templates v-model automatically maps the values to consts below, also if the values change in the code they
reflect on the template as well-->
<script setup lang="ts">
import { ref } from "vue";
import { useAuthStore } from "../stores/auth";

const auth = useAuthStore();
const email = ref("");
const password = ref("");
const password2 = ref("");
const firstName = ref("");
const lastName = ref("");
const error = ref("");
const success = ref("");

const handleSubmit = async () => {
  try {
    error.value = "";
    success.value = "";
    const recaptchaToken = "dummy-token";

    const result = await auth.register({
      email: email.value,
      password: password.value,
      password2: password2.value,
      first_name: firstName.value,
      last_name: lastName.value,
      recaptcha: recaptchaToken,
    });

    success.value = result.message || "Registration successful! You can now log in.";
  } catch (err: any) {
    error.value = err.response?.data?.error || "Registration failed";
  }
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
