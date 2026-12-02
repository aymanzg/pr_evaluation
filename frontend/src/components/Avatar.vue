<script setup>
import { computed, ref, watch } from 'vue'
const props = defineProps({ name: String, image: String, size: { type: String, default: 'md' } })
const initials = computed(() =>
  (props.name || '?').trim().split(/\s+/).slice(0, 2).map((w) => w[0]).join('').toUpperCase(),
)
const hue = computed(() => [...(props.name || '')].reduce((a, c) => a + c.charCodeAt(0), 0) % 360)
const broken = ref(false)
watch(() => props.image, () => (broken.value = false))
const cls = computed(() => ({ sm: 'h-8 w-8 text-xs', md: 'h-11 w-11 text-sm', lg: 'h-16 w-16 text-lg' })[props.size])
</script>

<template>
  <img v-if="image && !broken" :src="image" :alt="name" @error="broken = true" :class="cls" class="shrink-0 rounded-full object-cover" />
  <span
    v-else
    :class="cls"
    class="grid shrink-0 place-items-center rounded-full font-bold"
    :style="{ background: `hsl(${hue} 70% 92%)`, color: `hsl(${hue} 55% 35%)` }"
  >{{ initials }}</span>
</template>
