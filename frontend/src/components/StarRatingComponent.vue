<template>
  <div
    class="relative inline-block w-[80px] h-[20px] mr-8"
    role="img"
    :aria-label="`Rating: ${avg_rating} out of 5 stars`"
  >
    <!-- Background stars -->
    <div
      class="absolute inset-0 text-gray-300 text-xl leading-none"
      aria-hidden="true"
    >
      ★★★★★
    </div>

    <!-- Filled stars -->
    <div
      class="absolute inset-0 text-yellow-400 text-xl leading-none overflow-hidden"
      :style="{ width: starWidth }"
      aria-hidden="true"
    >
      ★★★★★
    </div>
  </div>
</template>


<script setup lang="ts">
import { computed } from "vue";

const props = defineProps<{
  avg_rating: number;
}>();

const starWidth = computed(() => {
  const rating = Math.max(0, Math.min(props.avg_rating || 0, 5));
  return `${(rating / 5) * 100}%`;
});
</script>
