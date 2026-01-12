<template>
  <div class="min-h-screen flex flex-col">
    <!-- Header -->
    <header
      class="sticky top-0 z-40 border-b"
      role="banner"
      :style="{
        backgroundImage: `url(${banner})`,
        backgroundSize: 'cover',
        backgroundPosition: 'center'
      }"
    >
      <!-- Overlay -->
      <div class="bg-black/60">
        <div
          class="max-w-7xl mx-auto px-4 py-3 flex items-center gap-4"
        >
          <!-- Logo / Brand -->
          <RouterLink
            to="/"
            class="text-xl font-bold text-white focus:outline-none focus:ring-2 focus:ring-white rounded p-3"
            aria-label="Go to homepage"
          >
            Niinuli's Book Shop
          </RouterLink>

          <!-- Navigation -->
          <nav class="flex-1" aria-label="Main navigation">
            <SearchBar @search="handleSearch" />
          </nav>

          <!-- User actions -->
          <div class="flex items-center gap-3">
            <CartPreview />
            <LoginBar />
          </div>
        </div>
      </div>
    </header>

    <!-- Page content -->
    <main class="flex-1" role="main">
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
import banner from "../assets/banner.png";

const router = useRouter();

function handleSearch(q: string) {
  if (!q) return;

  router.push({
    path: "/",
    query: { search: q },
  });
}
</script>
