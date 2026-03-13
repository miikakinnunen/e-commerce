<template>
  <div class="h-[70vh] flex flex-col items-center justify-center text-center p-6">
    <h1 class="text-6xl font-bold text-gray-800 mb-4">404</h1>
    <p class="text-xl text-gray-600 mb-6">
      Oops! The page you're looking for doesn't exist.
    </p>

    <router-link
      to="/"
      class="bg-gray-700 text-white px-6 py-3 rounded hover:bg-gray-900 transition"
    >
      Go back home
    </router-link>
  </div>
</template>
