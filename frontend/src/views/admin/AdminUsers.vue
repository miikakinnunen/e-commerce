<template>
  <div class="p-6 max-w-5xl mx-auto">
    <h1 class="text-2xl font-bold mb-6 text-gray-800">User Directory</h1>

    <div class="flex items-center justify-between mb-6">
      <button
        @click="goBack"
        class="px-4 py-2 rounded-lg bg-white border border-gray-300 text-sm font-medium
               hover:bg-gray-50 transition shadow-sm
               focus-visible:ring-2 focus-visible:ring-blue-500"
      >
        ← Back to Dashboard
      </button>

      <span class="text-sm text-gray-500">
        {{ admin.users.length }} user(s)
      </span>
    </div>

    <!-- SEARCH -->
    <div class="relative mb-8">
      <label for="user-search" class="sr-only">
        Search users
      </label>

      <input
        id="user-search"
        v-model="search"
        @input="onSearch"
        type="search"
        placeholder="Search by email or use keywords 'admins' or 'list_all'"
        class="w-full p-3 pl-10 border border-gray-300 rounded-xl shadow-sm
               focus:ring-2 focus:ring-gray-500 outline-none"
      />

      <span
        class="absolute left-3 top-3.5 text-gray-400"
        aria-hidden="true"
      >
        🔍
      </span>
    </div>

    <!-- MESSAGES -->
    <div
      v-if="admin.error"
      role="alert"
      class="p-3 mb-4 bg-red-50 border border-red-200 text-red-700 rounded-lg text-sm"
    >
      {{ admin.error }}
    </div>

    <div
      v-if="admin.message"
      role="status"
      class="p-3 mb-4 bg-green-50 border border-green-200 text-green-700 rounded-lg text-sm"
    >
      {{ admin.message }}
    </div>

    <!-- USER LIST -->
    <div v-if="admin.users.length" class="space-y-4">
      <div
        v-for="user in admin.users"
        :key="user.id"
        class="bg-white border border-gray-200 rounded-xl shadow-sm"
      >
        <!-- HEADER (NOW A BUTTON) -->
        <button
          type="button"
          class="w-full p-4 flex items-center justify-between text-left
                 hover:bg-gray-50 transition
                 focus-visible:ring-2 focus-visible:ring-blue-500"
          @click="toggle(user)"
          :aria-expanded="expandedId === user.id"
          :aria-controls="`user-details-${user.id}`"
        >
          <div class="flex items-center gap-4">
            <div
              class="w-10 h-10 rounded-full bg-blue-100 text-blue-600
                     flex items-center justify-center font-bold"
              aria-hidden="true"
            >
              {{ user.email[0].toUpperCase() }}
            </div>

            <div>
              <h2 class="font-semibold">{{ user.email }}</h2>
              <p class="text-xs text-gray-600">
                Joined {{ formatDate(user.date_joined) }}
              </p>
            </div>
          </div>

          <div class="flex items-center gap-2">
            <span
              v-if="user.is_superuser"
              class="px-2 py-1 bg-purple-100 text-purple-700
                     text-xs font-bold rounded"
            >
              Admin
            </span>

            <span
              v-if="user.is_2fa_enabled"
              class="px-2 py-1 bg-green-100 text-green-700
                     text-xs font-bold rounded"
            >
              2FA
            </span>

            <span
              class="text-xl text-gray-500"
              aria-hidden="true"
            >
              {{ expandedId === user.id ? "−" : "+" }}
            </span>
          </div>
        </button>

        <!-- DETAILS -->
        <div
          v-if="expandedId === user.id"
          :id="`user-details-${user.id}`"
          class="p-6 bg-gray-50 border-t"
        >
          <div class="grid md:grid-cols-2 gap-6">
            <!-- LEFT -->
            <section>
              <h3 class="text-xs font-bold text-gray-500 uppercase mb-3">
                Profile
              </h3>

              <p class="text-sm"><span class="text-gray-600">ID:</span> {{ user.id }}</p>
              <p class="text-sm"><span class="text-gray-600">First name:</span> {{ user.first_name || "—" }}</p>
              <p class="text-sm"><span class="text-gray-600">Last name:</span> {{ user.last_name || "—" }}</p>

              <!-- ROLE -->
              <div class="mt-4">
                <label for="role-select" class="block font-semibold text-sm mb-1">
                  Role
                </label>

                <select
                  id="role-select"
                  v-model="roleDraft"
                  class="w-full p-2 border rounded border-gray-300
                         focus-visible:ring-2 focus-visible:ring-blue-500"
                >
                  <option value="admin">Admin</option>
                  <option value="customer">Customer</option>
                </select>

                <button
                  @click="updateRole(user)"
                  class="mt-2 px-3 py-1.5 bg-gray-700 text-white
                         rounded text-xs font-semibold hover:bg-gray-900
                         focus-visible:ring-2 focus-visible:ring-gray-500"
                >
                  Update Role
                </button>
              </div>

              <!-- DELETE -->
              <button
                @click.stop="remove(user.id)"
                class="mt-6 px-3 py-1.5 bg-red-50 text-red-600
                       border border-red-200 rounded text-xs font-semibold
                       hover:bg-red-100
                       focus-visible:ring-2 focus-visible:ring-red-500"
              >
                Delete User
              </button>
            </section>

            <!-- RIGHT -->
            <section>
              <h3 class="text-xs font-bold text-gray-500 uppercase mb-3">
                Addresses
              </h3>

              <div v-if="user.addresses?.length" class="space-y-3">
                <div
                  v-for="addr in sortedAddresses(user.addresses)"
                  :key="addr.id"
                  class="p-3 bg-white border rounded text-sm relative"
                >
                  <span
                    v-if="addr.is_default"
                    class="absolute top-2 right-2 text-xs
                           bg-green-600 text-white px-2 rounded"
                  >
                    Default
                  </span>

                  <p class="font-medium">{{ addr.address_line1 }}</p>
                  <p v-if="addr.address_line2">{{ addr.address_line2 }}</p>
                  <p class="text-gray-700">
                    {{ addr.postal_code }} {{ addr.city }}, {{ addr.country }}
                  </p>
                  <p class="text-xs text-gray-500 mt-1">
                    📞 {{ addr.phone_number }}
                  </p>
                </div>
              </div>

              <p v-else class="text-sm text-gray-500 italic">
                No addresses saved.
              </p>
            </section>
          </div>
        </div>
      </div>
    </div>

    <!-- EMPTY -->
    <div
      v-else
      class="text-center py-20 bg-gray-50 rounded-xl border-2 border-dashed border-gray-200"
    >
      <p class="text-gray-600">No users found.</p>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from "vue";
import { useAdminStore } from "../../stores/admin";
import { useRouter } from "vue-router";
import type { UserAddress } from "../../services/authService";

const admin = useAdminStore();
const router = useRouter();

const search = ref("");
const expandedId = ref<number | null>(null);
const roleDraft = ref<"admin" | "customer">("customer");

onMounted(() => {
  admin.message = "";
  admin.error = "";
  admin.users = [];
  admin.searchQuery = "";
});

function toggle(user: any) {
  expandedId.value = expandedId.value === user.id ? null : user.id;
  roleDraft.value = user.is_superuser ? "admin" : "customer";
}

async function updateRole(user: any) {
  const isStaff = roleDraft.value === "admin";

  if (user.is_superuser === isStaff) {
    admin.displayMessage("Role unchanged");
    return;
  }

  try {
    await admin.updateUserRole(user.id, { is_superuser: isStaff, is_staff: isStaff });
    user.is_superuser = isStaff;
  } catch {
    roleDraft.value = user.is_superuser ? "admin" : "customer";
  }
}

async function remove(id: number) {
  if (confirm("Are you sure you want to permanently delete this user?")) {
    await admin.deleteUser(id);
    expandedId.value = null;
  }
}

function sortedAddresses(addresses: UserAddress[] = []) {
  return [...addresses].sort((a, b) =>
    a.is_default === b.is_default ? 0 : a.is_default ? -1 : 1
  );
}

function formatDate(date: string) {
  return new Date(date).toLocaleDateString();
}

let timer: any;
function onSearch() {
  clearTimeout(timer);
  if (!search.value.trim()) {
    admin.users = [];
    return;
  }

  
  timer = setTimeout(() => {
    admin.searchQuery = search.value.trim();
    admin.fetchUsers();
  }, 500);
}

function goBack() {
  router.push("/admin");
}
</script>
