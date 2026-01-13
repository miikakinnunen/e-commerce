<template>
  <div class="p-6 max-w-5xl mx-auto">
    <h1 class="text-2xl font-bold mb-6 text-gray-800">User Directory</h1>

    <div class="flex items-center justify-between mb-6">
      <button
        @click="goBack"
        class="px-4 py-2 rounded-lg bg-white border border-gray-300 text-sm font-medium hover:bg-gray-50 transition shadow-sm"
      >
        ← Back to Dashboard
      </button>

      <span class="text-sm text-gray-500">
        {{ admin.users.length }} user(s)
      </span>
    </div>

    <!-- SEARCH -->
    <div class="relative mb-8">
      <input
        v-model="search"
        @input="onSearch"
        placeholder="Search by email or type 'admins'..."
        class="w-full p-3 pl-10 border border-gray-300 rounded-xl shadow-sm focus:ring-2 focus:ring-blue-500 outline-none"
      />
      <span class="absolute left-3 top-3.5 text-gray-400">🔍</span>
    </div>

    <!-- MESSAGES -->
    <div
      v-if="admin.error"
      class="p-3 mb-4 bg-red-50 border border-red-200 text-red-700 rounded-lg text-sm"
    >
      {{ admin.error }}
    </div>

    <div
      v-if="admin.message"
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
        <!-- HEADER -->
        <div
          class="p-4 flex items-center justify-between cursor-pointer"
          @click="toggle(user)"
        >
          <div class="flex items-center gap-4">
            <div
              class="w-10 h-10 rounded-full bg-blue-100 text-blue-600 flex items-center justify-center font-bold"
            >
              {{ user.email[0].toUpperCase() }}
            </div>

            <div>
              <h3 class="font-semibold">{{ user.email }}</h3>
              <p class="text-xs text-gray-500">
                Joined {{ formatDate(user.date_joined) }}
              </p>
            </div>
          </div>

          <div class="flex items-center gap-2">
            <span
              v-if="user.is_staff"
              class="px-2 py-1 bg-purple-100 text-purple-700 text-[10px] font-bold rounded"
            >
              Admin
            </span>
            <span
              v-if="user.is_2fa_enabled"
              class="px-2 py-1 bg-green-100 text-green-700 text-[10px] font-bold rounded"
            >
              2FA
            </span>
            <span class="text-xl text-gray-400">
              {{ expandedId === user.id ? "−" : "+" }}
            </span>
          </div>
        </div>

        <!-- DETAILS -->
        <div
          v-if="expandedId === user.id"
          class="p-6 bg-gray-50 border-t"
        >
          <div class="grid md:grid-cols-2 gap-6">
            <!-- LEFT -->
            <section>
              <h4 class="text-xs font-bold text-gray-400 uppercase mb-3">
                Profile
              </h4>

              <p class="text-sm"><span class="text-gray-500">ID:</span> {{ user.id }}</p>
              <p class="text-sm"><span class="text-gray-500">First name:</span> {{ user.first_name || "—" }}</p>
              <p class="text-sm"><span class="text-gray-500">Last name:</span> {{ user.last_name || "—" }}</p>

              <!-- ROLE -->
              <div class="mt-4">
                <label class="block font-semibold text-sm mb-1">Role</label>

                <select
                  v-model="roleDraft"
                  class="w-full p-2 border rounded border-gray-300"
                >
                  <option value="admin">Admin</option>
                  <option value="customer">Customer</option>
                </select>

                <button
                  @click="updateRole(user)"
                  class="mt-2 px-3 py-1.5 bg-blue-600 text-white rounded text-xs font-semibold hover:bg-blue-700"
                >
                  Update Role
                </button>
              </div>

              <!-- DELETE -->
              <button
                @click.stop="remove(user.id)"
                class="mt-6 px-3 py-1.5 bg-red-50 text-red-600 border border-red-200 rounded text-xs font-semibold hover:bg-red-100"
              >
                Delete User
              </button>
            </section>

            <!-- RIGHT -->
            <section>
              <h4 class="text-xs font-bold text-gray-400 uppercase mb-3">
                Addresses
              </h4>

              <div v-if="user.addresses?.length" class="space-y-3">
                <div
                  v-for="addr in sortedAddresses(user.addresses)"
                  :key="addr.id"
                  class="p-3 bg-white border rounded text-sm relative"
                >
                  <span
                    v-if="addr.is_default"
                    class="absolute top-2 right-2 text-[10px] bg-green-500 text-white px-1.5 rounded"
                  >
                    Default
                  </span>

                  <p class="font-medium">{{ addr.address_line1 }}</p>
                  <p v-if="addr.address_line2">{{ addr.address_line2 }}</p>
                  <p class="text-gray-600">
                    {{ addr.postal_code }} {{ addr.city }}, {{ addr.country }}
                  </p>
                  <p class="text-xs text-gray-400 mt-1">
                    📞 {{ addr.phone_number }}
                  </p>
                </div>
              </div>

              <p v-else class="text-sm text-gray-400 italic">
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
      <p class="text-gray-500">No users found.</p>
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

onMounted(async () => {
  admin.message = ""
  admin.error = ""
  admin.users = []
  admin.searchQuery = "";
});

function toggle(user: any) {
  expandedId.value = expandedId.value === user.id ? null : user.id;
  roleDraft.value = user.is_staff ? "admin" : "customer";
}

async function updateRole(user: any) {
  const originalValue = roleDraft.value
  const isStaff = roleDraft.value === "admin";

  if (user.is_staff === isStaff) {
    admin.displayMessage("Role unchanged");
    return;
  }

  try {
    await admin.updateUserRole(user.id, {
      is_staff: isStaff,
    });
    user.is_staff = isStaff;
  } catch (err) {
    roleDraft.value = originalValue
  }
}

async function remove(id: number) {
  if (confirm("Are you sure you want to PERMANENTLY delete this user? This action cannot be undone.")) {
    await admin.deleteUser(id);
    expandedId.value = null;
  }
}

function sortedAddresses(addresses: UserAddress[] | undefined) {
  if (!addresses) return [];
  
  return [...addresses].sort((a, b) => (a.is_default === b.is_default ? 0 : a.is_default ? -1 : 1));
}

function formatDate(date: string) {
  return new Date(date).toLocaleDateString();
}

let timer: any;
function onSearch() {
  if (search.value.length === 0) {
    admin.users = []
    return
  }
  const val = search.value.trim();
  const isNumeric = /^\d+$/.test(val);

  if (!isNumeric && val.length < 4) return;
  clearTimeout(timer);
  timer = setTimeout(() => {
    admin.searchQuery = search.value;
    admin.fetchUsers();
  }, 500);
}

function goBack() {
  router.push("/admin");
}
</script>
