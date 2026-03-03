<template>
  <div id="app">
      <div 
        v-if="loading" 
        class="flex flex-col items-center justify-center min-h-[70vh] w-full"
      >
        <div class="relative">
          <div class="animate-spin rounded-full h-16 w-16 border-4 border-gray-200"></div>
          <div class="animate-spin rounded-full h-16 w-16 border-t-4 border-blue-600 absolute top-0 left-0"></div>
        </div>
  </div>
    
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
