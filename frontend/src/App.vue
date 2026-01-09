<template>
  <div id="app">
    <!-- Show loading until auth is initialized -->
    <div v-if="loading">Loading...</div>
    
    <!-- Once loaded, show router -->
    <router-view v-else />
    <site-footer />
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from "vue";
import { useAuthStore } from "./stores/auth";
import SiteFooter from "./components/SiteFooter.vue";


const auth = useAuthStore();
const loading = ref(true);

onMounted(async () => {
  try {
    await auth.initializeAuth(); // fetch access token if refresh cookie exists
  } catch (err) {
    console.error(err);
  } finally {
    loading.value = false;
  }
});
</script>
