<script setup>
import { computed } from 'vue'
import { t, levelNum } from '../i18n'
const props = defineProps({ level: String })
const n = computed(() => levelNum(props.level))
</script>

<template>
  <span v-if="level" class="chip" :class="`lvl-${n}`" style="background: color-mix(in srgb, var(--lc) 14%, transparent); color: var(--lc)">
    {{ t(level) }}
  </span>
</template>
