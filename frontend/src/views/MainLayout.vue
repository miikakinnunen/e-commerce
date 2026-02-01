<!--MainLayout-->
<template>
  <div class="min-h-screen flex flex-col">
    <!-- Header -->
    <header
      class="sticky top-0 z-40 border-b border-white/10 shadow-sm opacity-100"
      role="banner"
      :style="{
        backgroundImage: `url(${banner})`,
        backgroundSize: 'center',
        backgroundPosition: 'bottom'
      }"
    >
      <!-- Overlay -->
      <div class="bg-gradient-to-b from-black/70 via-black/60 to-black/70">
        <div
          class="max-w-7xl mx-auto px-4 py-4 flex flex-wrap items-center justify-between gap-y-4"
        >
          <!-- Logo / Brand -->
          <RouterLink
            to="/"
            class="text-4xl sm:text-xl font-extrabold tracking-tight text-white
                  focus:outline-none focus:ring-2 focus:ring-white rounded-lg px-3 py-2
                  hover:opacity-90 transition"
          >
            Niinuli’s Book Shop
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
    <main class="flex-1 bg-neutral-100" role="main">
      <RouterView />
    </main>

    <site-footer />

  </div>
</template>


<script setup lang="ts">
import { useRouter } from "vue-router";
import SearchBar from "../components/SearchBar.vue";
//import CartPreview from "../components/CartPreview.vue";
//import UserMenu from "@/components/UserMenu.vue";
import LoginBar from "../components/LoginBar.vue";
import banner from "../assets/header2.png";
import SiteFooter from "../components/SiteFooter.vue";

const router = useRouter();

function handleSearch(q: string) {
  if (!q) return;

  router.push({
    path: "/",
    query: { search: q },
  });
}
</script>
