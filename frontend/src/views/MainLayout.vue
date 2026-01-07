<template>
  <div class="min-h-screen flex flex-col">
    <!-- Header -->
    <header class="sticky top-0 z-40 border-b bg-cyan-500">
      <div class="max-w-7xl mx-auto px-4 py-3 flex items-center gap-4">
        <RouterLink to="/" class="text-xl font-bold">
          BookStore
        </RouterLink>

        <div class="flex-1">
          <SearchBar @search="handleSearch" />
        </div>

        <CartPreview />
        <LoginBar />
      </div>
    </header>

    <!-- Page content -->
    <main class="flex-1">
      <RouterView />
    </main>
  </div>
</template>

<script setup lang="ts">
import { useRouter } from "vue-router";
import SearchBar from "../components/SearchBar.vue";
//import CartPreview from "../components/CartPreview.vue";
//import UserMenu from "@/components/UserMenu.vue";
import LoginBar from "../components/LoginBar.vue";

const router = useRouter();

function handleSearch(q: string) {
  if (!q) return;

  router.push({
    path: "/",
    query: { search: q },
  });
}
</script>
