<script setup>
import { store } from '../store'
import ConfirmDialog from './ConfirmDialog.vue'
</script>

<template>
  <div class="pointer-events-none fixed inset-x-0 bottom-20 z-50 flex flex-col items-center gap-2 px-4 md:bottom-6">
    <transition-group name="fade">
      <div
        v-for="m in store.toasts"
        :key="m.id"
        class="pointer-events-auto max-w-lg rounded-2xl px-4 py-2.5 text-sm font-medium text-white shadow-xl"
        :class="m.tone === 'error' ? 'bg-[var(--l1)]' : m.tone === 'warn' ? 'bg-[var(--l2)]' : 'bg-[#1f1c2e] dark:bg-white dark:text-[#1f1c2e]'"
      >{{ m.message }}</div>
    </transition-group>
  </div>
  <ConfirmDialog />
</template>
