<script setup>
import { computed } from 'vue'
import { Check } from 'lucide-vue-next'
import { lang } from '../i18n'

const props = defineProps({
  points: { type: Array, default: () => [] },
  modelValue: { type: Array, default: () => [] },
  disabled: Boolean,
})
const emit = defineEmits(['update:modelValue'])

const selected = computed(() => new Set(props.modelValue))
const label = (p) => (lang.value === 'ar' && p.label_ar ? p.label_ar : p.label)
const desc = (p) => (lang.value === 'ar' && p.description_ar ? p.description_ar : p.description)
const chosen = computed(() => props.points.filter((p) => selected.value.has(p.name)))

function toggle(p) {
  if (props.disabled) return
  const next = selected.value.has(p.name) ? props.modelValue.filter((x) => x !== p.name) : [...props.modelValue, p.name]
  emit('update:modelValue', next)
}
</script>

<template>
  <div>
    <div class="flex flex-wrap gap-2">
      <button
        v-for="p in disabled ? chosen : points" :key="p.name" type="button" :title="desc(p)" @click="toggle(p)"
        :disabled="disabled"
        class="inline-flex items-center gap-1.5 rounded-full border px-3 py-1.5 text-xs font-medium transition"
        :class="selected.has(p.name) ? 'shadow-sm' : 'border-line text-ink2 hover:border-[var(--muted)]'"
        :style="selected.has(p.name) ? { borderColor: p.color, background: p.color + '1a', color: 'var(--ink-main)' } : {}"
      >
        <span>{{ p.icon }}</span>{{ label(p) }}
        <Check v-if="selected.has(p.name) && !disabled" class="h-3.5 w-3.5" :style="{ color: p.color }" />
      </button>
    </div>
    <ul v-if="chosen.length" class="mt-3 space-y-1.5">
      <li v-for="p in chosen" :key="p.name" class="flex gap-2 text-xs leading-relaxed text-muted">
        <span class="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full" :style="{ background: p.color }" />
        <span><b class="text-ink">{{ label(p) }}</b> — {{ desc(p) }}</span>
      </li>
    </ul>
  </div>
</template>
