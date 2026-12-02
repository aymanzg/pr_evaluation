<script setup>
defineProps({ label: String, value: [String, Number], icon: Object, tone: { type: String, default: 'brand' } })
</script>

<template>
  <div class="card flex items-center gap-4 p-5">
    <div class="grid h-12 w-12 shrink-0 place-items-center rounded-2xl bg-brand/10 text-brand">
      <component :is="icon" class="h-5 w-5" />
    </div>
    <div class="min-w-0">
      <div class="tnum text-2xl font-bold leading-tight">{{ value }}</div>
      <div class="truncate text-xs text-muted">{{ label }}</div>
    </div>
  </div>
</template>
