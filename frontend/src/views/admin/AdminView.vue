<template>
    
    <div class="grid justify-center">
        <button
      @click="mainPage"
      class="mt-8 max-w-xs justify-center px-3 py-1.5 rounded-lg bg-gray-100 border border-gray-300 text-sm hover:bg-gray-200 transition"
    >
      ← Main Page
    </button>
    </div>
    <h1 class="text-3xl font-bold text-gray-800 mb-8 flex justify-center mt-4 font-sans">
    Admin Management
  </h1>

  <div class="main-container flex justify-center">

        <div class="w-full max-w-xs p-2 bg-white rounded-xl shadow-lg border border-gray-200">

            <div class="flex flex-col space-y-2">
        
        <button class="
                        bg-gray-100 
                        py-2 px-4 
                        rounded-lg 
                        text-gray-700 
                        font-medium 
                        text-center 
                        hover:bg-indigo-200 
                        hover:text-indigo-700 
                        transition duration-150
                    "
                @click="categories">
                        Categories
                    </button>
        
        <button class="
                        bg-gray-100 
                        py-2 px-4 
                        rounded-lg 
                        text-gray-700 
                        font-medium 
                        text-center 
                        hover:bg-indigo-200 
                        hover:text-indigo-700 
                        transition duration-150
                    "
                @click="books">
                        Books
                    </button>

        <button class="
                        bg-gray-100 
                        py-2 px-4 
                        rounded-lg 
                        text-gray-700 
                        font-medium 
                        text-center 
                        hover:bg-indigo-200 
                        hover:text-indigo-700 
                        transition duration-150
                    "
                    @click="users">
                        Users
                    </button>
        
        <button class="
                        bg-gray-100 
                        py-2 px-4 
                        rounded-lg 
                        text-gray-700 
                        font-medium 
                        text-center 
                        hover:bg-indigo-200
                        hover:text-indigo-700 
                        transition duration-150
                    "
                    @click="orders">
                        Orders
                    </button>

        <button class="
                        bg-gray-100 
                        py-2 px-4 
                        rounded-lg 
                        text-gray-700 
                        font-medium 
                        text-center 
                        hover:bg-indigo-200
                        hover:text-indigo-700 
                        transition duration-150
                    "
                    @click="shippingOptions">
                        Shipping Options
                    </button>

        <button class="
                        bg-gray-100 
                        py-2 px-4 
                        rounded-lg 
                        text-gray-700 
                        font-medium 
                        text-center 
                        hover:bg-indigo-200
                        hover:text-indigo-700 
                        transition duration-150
                    "
                    @click="reviews">
                        Reviews
                    </button>

        <button class="
                        bg-gray-100 
                        py-2 px-4 
                        rounded-lg 
                        text-gray-700 
                        font-medium 
                        text-center 
                        hover:bg-indigo-200
                        hover:text-indigo-700 
                        transition duration-150
                    "
                    @click="bulk">
                        Import books
                    </button>

      </div>
    </div>

  </div>
</template>

<script setup lang="ts">
import router from "../../router";
import { onMounted } from "vue";
import { useAdminStore } from "../../stores/admin";

const admin = useAdminStore();

onMounted(async () => {
  admin.reviews = []
  admin.error = ""
  await admin.fetchReviews();
})


function categories() {
  router.push("/admin/categories")
}

function books() {
  router.push("/admin/books")
}

function mainPage() {
  router.push("/")
}

function orders() {
  router.push("/admin/orders")
}

function users() {
  router.push("/admin/users")
}

function shippingOptions() {
  router.push("/admin/shipping-options")
}

function reviews() {
  router.push("/admin/reviews")
}

function bulk() {
  router.push("/admin/bulk-upload")
}
</script>