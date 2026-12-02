<script setup>
import { computed } from 'vue'
const props = defineProps({ values: Array })
const pts = computed(() => {
  const v = props.values || []
  const n = v.length
  return v.map((s, i) => `${(i / (n - 1)) * 100},${30 - (Number(s) / 5) * 28}`).join(' ')
})
</script>

<template>
  <svg v-if="(values || []).length > 1" viewBox="0 -2 100 34" preserveAspectRatio="none" class="ltr h-8 w-full">
    <polyline :points="pts" fill="none" stroke="#4f3ff0" stroke-width="2" vector-effect="non-scaling-stroke" stroke-linejoin="round" />
  </svg>
</template>
