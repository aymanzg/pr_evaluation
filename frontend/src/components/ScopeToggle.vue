<script setup>
import { User, Building2 } from 'lucide-vue-next'
import { store } from '../store'
import { t } from '../i18n'

const emit = defineEmits(['change'])
function pick(v) {
  if (store.scope === v) return
  store.scope = v
  try { localStorage.setItem('pe-scope', v) } catch (e) { /* storage unavailable */ }
  emit('change', v)
}
</script>

<template>
  <div v-if="store.boot?.can_view_all" class="seg bg-panel" :title="t('Your own evaluations first; switch to see the whole company.')">
    <button class="inline-flex items-center gap-1" :class="{ on: store.scope === 'mine' }" @click="pick('mine')"><User class="h-3.5 w-3.5" />{{ t('Mine') }}</button>
    <button class="inline-flex items-center gap-1" :class="{ on: store.scope === 'all' }" @click="pick('all')"><Building2 class="h-3.5 w-3.5" />{{ t('All company') }}</button>
  </div>
</template>
