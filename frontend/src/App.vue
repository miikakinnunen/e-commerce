<template>
  <div id="app">
    <div v-if="loading">Loading...</div>
    
    <router-view v-else />
    
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from "vue";
import { useAuthStore } from "./stores/auth";



const auth = useAuthStore();
const loading = ref(true);

onMounted(async () => {
  try {
    await auth.initializeAuth(); 
  } catch (err) {
    console.error(err);
  } finally {
    loading.value = false;
  }
});
</script>
