<script setup>
import { X } from 'lucide-vue-next'
import { onMounted, onBeforeUnmount } from 'vue'
const props = defineProps({ title: String, wide: Boolean })
const emit = defineEmits(['close'])
function onKey(e) {
  if (e.key === 'Escape') emit('close')
}
onMounted(() => window.addEventListener('keydown', onKey))
onBeforeUnmount(() => window.removeEventListener('keydown', onKey))
</script>

<template>
  <teleport to="body">
    <div class="fixed inset-0 z-40 flex items-end justify-center bg-black/40 p-0 sm:items-center sm:p-6" @click.self="emit('close')">
      <div :class="wide ? 'sm:max-w-3xl' : 'sm:max-w-md'" class="flex max-h-[92vh] w-full flex-col rounded-t-panel bg-panel shadow-2xl sm:rounded-panel">
        <div class="flex items-center gap-3 px-6 pb-2 pt-5">
          <h3 class="text-lg font-bold">{{ title }}</h3>
          <button class="icon-btn ms-auto" @click="emit('close')"><X class="h-5 w-5" /></button>
        </div>
        <div class="min-h-0 flex-1 overflow-y-auto px-6 pb-4"><slot /></div>
        <div v-if="$slots.footer" class="flex flex-wrap items-center justify-end gap-2 border-t border-line px-6 py-4"><slot name="footer" /></div>
      </div>
    </div>
  </teleport>
</template>
