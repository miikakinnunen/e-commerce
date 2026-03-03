<!--MainLayout-->
<template>
  <div class="min-h-screen flex flex-col">
    <!-- Header -->
    <header
      class="sticky top-0 z-40"
      role="banner"
      :style="{
        backgroundImage: `url(${banner})`,
        backgroundSize: 'cover',
        backgroundPosition: 'center',
      }"
    >
      <div class="bg-gradient-to-b from-black/75 to-black/55 border-b border-white/10 backdrop-blur-sm">
        <div class="max-w-7xl mx-auto px-4 py-4 flex flex-wrap items-center justify-between gap-y-3">

          <!-- Logo -->
          <RouterLink
            to="/"
            class="text-xl sm:text-2xl font-bold tracking-tight text-white hover:opacity-80 transition-opacity focus:outline-none focus:ring-2 focus:ring-white/50 rounded-lg px-2 py-1"
            aria-label="Niinuli's Book Shop — home"
          >
            Niinuli's Book Shop
          </RouterLink>

          <!-- Search -->
          <nav class="flex-1 mx-4" aria-label="Main navigation">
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
    <main class="flex-1 bg-gray-50" role="main">
      <RouterView />
    </main>

    <SiteFooter />
  </div>
</template>

<script setup lang="ts">
import { useRouter } from "vue-router";
import SearchBar from "../components/SearchBar.vue";
import LoginBar from "../components/LoginBar.vue";

import banner from "../assets/header2.png";
import SiteFooter from "../components/SiteFooter.vue";

const router = useRouter();

function handleSearch(q: string) {
  if (!q.trim()) return;
  router.push({ path: "/", query: { search: q } });
}
</script>