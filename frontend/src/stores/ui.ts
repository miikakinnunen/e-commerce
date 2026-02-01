import { defineStore } from 'pinia';
import { ref } from 'vue';

export const useUIStore = defineStore('ui', () => {
  const activeMenu = ref<string | null>(null);

  function openMenu(name: string) {
    activeMenu.value = name;
  }

  function closeAll() {
    activeMenu.value = null;
  }

  return { activeMenu, openMenu, closeAll };
});