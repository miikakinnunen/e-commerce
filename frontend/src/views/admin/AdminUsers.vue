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
      <span v-if="admin.users" class="text-sm text-gray-500">
        Found {{ admin.users.length }} user(s)
      </span>
    </div>

    <div class="relative mb-8">
      <input
        v-model="search"
        @input="onSearch"
        placeholder="Search by email or type 'admins'..."
        class="w-full p-3 pl-10 border border-gray-300 rounded-xl shadow-sm focus:ring-2 focus:ring-blue-500 focus:border-transparent outline-none transition"
      />
      <span class="absolute left-3 top-3.5 text-gray-400">🔍</span>
    </div>

    <div v-if="admin.error" class="p-3 mb-4 bg-red-50 border border-red-200 text-red-700 rounded-lg text-sm">
      {{ admin.error }}
    </div>
    <div v-if="admin.message" class="p-3 mb-4 bg-green-50 border border-green-200 text-green-700 rounded-lg text-sm">
      {{ admin.message }}
    </div>

    <div v-if="admin.users && admin.users.length > 0" class="space-y-4">
      <div 
        v-for="user in admin.users" 
        :key="user.id" 
        class="bg-white border border-gray-200 rounded-xl overflow-hidden shadow-sm hover:shadow-md transition-shadow"
      >
        <div class="p-4 flex items-center justify-between cursor-pointer" @click="toggle(user)">
          <div class="flex items-center gap-4">
            <div class="w-10 h-10 rounded-full bg-blue-100 text-blue-600 flex items-center justify-center font-bold">
              {{ user.email[0].toUpperCase() }}
            </div>
            <div>
              <h3 class="font-semibold text-gray-900">{{ user.email }}</h3>
              <p class="text-xs text-gray-500">Joined: {{ new Date(user.date_joined).toLocaleDateString() }}</p>
            </div>
          </div>
          
          <div class="flex items-center gap-3">
            <span v-if="user.is_staff" class="px-2 py-1 bg-purple-100 text-purple-700 text-[10px] font-bold uppercase rounded">
              Admin
            </span>
            <span v-if="user.is_2fa_enabled" class="px-2 py-1 bg-green-100 text-green-700 text-[10px] font-bold uppercase rounded">
              2FA Active
            </span>
            <span class="text-gray-400 text-xl">{{ expanded === user.id ? '−' : '+' }}</span>
          </div>
        </div>

        <div v-if="expanded === user.id" class="p-6 bg-gray-50 border-t border-gray-100">
          <div class="grid md:grid-cols-2 gap-6">
            
            <section>
              <h4 class="text-xs font-bold text-gray-400 uppercase tracking-wider mb-3">Profile Details</h4>
              <div class="space-y-2 text-sm">
                <p><span class="text-gray-500">First Name:</span> {{ user.first_name || 'N/A' }}</p>
                <p><span class="text-gray-500">Last Name:</span> {{ user.last_name || 'N/A' }}</p>
                <p><span class="text-gray-500">User ID:</span> {{ user.id }}</p>
              </div>

              <div>
                <label class="block font-semibold text-sm mb-1">Role</label>
                <select
                  v-model="selectedRole"
                  class="w-full p-2 border rounded border-gray-300 focus:outline-none focus:ring-1 focus:ring-blue-500"
                >
                  <option value="admin">Admin</option>
                  <option value="customer">Customer</option>"
                </select>

                <button
                  @click="updateRole(user)"
                  class="mt-2 px-3 py-1.5 bg-blue-600 text-white rounded text-xs font-semibold hover:bg-blue-700 transition"
                >
                  Update Role
                </button>
              </div>
              
              <div class="mt-6 flex gap-2">
                <button 
                  @click.stop="remove(user.id)" 
                  class="px-3 py-1.5 bg-red-50 text-red-600 border border-red-200 rounded text-xs font-semibold hover:bg-red-100 transition"
                >
                  Delete User
                </button>
              </div>
            </section>

            <section>
              <h4 class="text-xs font-bold text-gray-400 uppercase tracking-wider mb-3">Stored Addresses</h4>
              <div v-if="user.addresses && user.addresses.length > 0" class="space-y-3">
                <div 
                  v-for="addr in sortedAddresses(user.addresses)" 
                  :key="addr.id" 
                  class="p-3 bg-white border border-gray-200 rounded-lg text-sm relative"
                >
                  <span v-if="addr.is_default" class="absolute top-2 right-2 text-[10px] bg-green-500 text-white px-1.5 rounded">Default</span>
                  <p class="font-medium text-gray-800">{{ addr.address_line1 }}</p>
                  <p v-if="addr.address_line2">{{ addr.address_line2 }}</p>
                  <p class="text-gray-600">{{ addr.postal_code }} {{ addr.city }}, {{ addr.country }}</p>
                  <p class="text-xs text-gray-400 mt-1">📞 {{ addr.phone_number }}</p>
                </div>
              </div>
              <p v-else class="text-sm text-gray-400 italic">No addresses saved for this user.</p>
            </section>

          </div>
        </div>
      </div>
    </div>

    <div v-else-if="!admin.loading" class="text-center py-20 bg-gray-50 rounded-xl border-2 border-dashed border-gray-200">
      <p class="text-gray-500">No users found matching your search.</p>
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
const selectedRole = ref<"admin" | "customer">("customer");

const search = ref("");
const expanded = ref<number | null>(null);

onMounted(async () => {
  admin.message = ""
  admin.error = ""
  admin.users = []
  admin.searchQuery = "";
});

function toggle(user: any) {
  if (expanded.value === user.id) {
    expanded.value = null;
    return;
  }

  expanded.value = user.id;

  // derive role from is_staff
  selectedRole.value = user.is_staff ? "admin" : "customer";
}

async function updateRole(user: any) {
  const originalValue = selectedRole.value
  const isStaff = selectedRole.value === "admin";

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
    selectedRole.value = originalValue
  }
}


async function remove(id: number) {
  if (confirm("Are you sure you want to PERMANENTLY delete this user? This action cannot be undone.")) {
    await admin.deleteUser(id);
  }
}

function sortedAddresses(addresses: UserAddress[] | undefined) {
  if (!addresses) return [];
  
  // Create a shallow copy and sort it
  // Boolean subtraction (true - false) results in -1, putting true first
  return [...addresses].sort((a, b) => (a.is_default === b.is_default ? 0 : a.is_default ? -1 : 1));
}

function goBack() {
  router.push("/admin");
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
</script>