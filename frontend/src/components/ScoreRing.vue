<script setup>
import { computed } from 'vue'
import { levelFor, fmtScore } from '../i18n'
const props = defineProps({ score: Number, size: { type: Number, default: 140 }, stroke: { type: Number, default: 11 } })
const r = computed(() => (props.size - props.stroke) / 2)
const c = computed(() => 2 * Math.PI * r.value)
const lvl = computed(() => levelFor(props.score))
const color = computed(() => (lvl.value ? `var(--l${lvl.value.n})` : 'var(--line)'))
</script>

<template>
  <div class="relative" :style="{ width: size + 'px', height: size + 'px' }">
    <svg :viewBox="`0 0 ${size} ${size}`" class="h-full w-full -rotate-90">
      <circle :cx="size / 2" :cy="size / 2" :r="r" fill="none" stroke="var(--field)" :stroke-width="stroke" />
      <circle
        :cx="size / 2" :cy="size / 2" :r="r" fill="none" :stroke="color" :stroke-width="stroke" stroke-linecap="round"
        :stroke-dasharray="c" :stroke-dashoffset="c * (1 - (score || 0) / 5)"
        style="transition: stroke-dashoffset 0.45s ease, stroke 0.45s"
      />
    </svg>
    <div class="absolute inset-0 flex flex-col items-center justify-center">
      <span class="tnum font-bold leading-none" :style="{ fontSize: size / 4.6 + 'px' }">{{ fmtScore(score) }}</span>
      <span class="mt-1 text-xs text-muted">/ 5</span>
    </div>
  </div>
</template>
