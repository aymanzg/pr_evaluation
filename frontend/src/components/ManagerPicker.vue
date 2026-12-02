<script setup>
import { ref, watch } from 'vue'
import { ChevronDown, Search, UserCog } from 'lucide-vue-next'
import { call } from '../api'
import { store } from '../store'
import { t } from '../i18n'
import Avatar from './Avatar.vue'

const props = defineProps({ value: String, label: String })
const emit = defineEmits(['pick'])
const open = ref(false)
const txt = ref('')
const rows = ref([])
let timer

async function search() {
  rows.value = await call('search_employees', { txt: txt.value, only_managers: txt.value ? 0 : 1 })
}
watch(open, (v) => v && search())
watch(txt, () => {
  clearTimeout(timer)
  timer = setTimeout(search, 250)
})
function pick(emp) {
  open.value = false
  emit('pick', emp)
}
</script>

<template>
  <div class="relative">
    <button class="btn" @click="open = !open">
      <UserCog class="h-4 w-4 text-brand" />
      <span class="text-muted">{{ t('View as manager') }}:</span>
      <span class="max-w-[12rem] truncate">{{ label || '—' }}</span>
      <ChevronDown class="h-4 w-4" />
    </button>
    <div v-if="open" class="menu end-0 w-80" @click.stop>
      <div class="relative mb-1">
        <Search class="pointer-events-none absolute start-3 top-3 h-4 w-4 text-muted" />
        <input v-model="txt" class="input ps-9" :placeholder="t('Search employee…')" autofocus />
      </div>
      <button v-if="store.boot.employee" class="menu-item" @click="pick(null)">{{ t('My own team') }}</button>
      <div class="max-h-72 overflow-y-auto">
        <button v-for="r in rows" :key="r.name" class="menu-item" :class="{ 'bg-field': r.name === value }" @click="pick(r.name)">
          <Avatar :name="r.employee_name" :image="r.image" size="sm" />
          <span class="min-w-0">
            <span class="block truncate">{{ r.employee_name }}</span>
            <span class="block truncate text-xs text-muted">{{ r.designation || r.name }}</span>
          </span>
        </button>
      </div>
    </div>
    <div v-if="open" class="fixed inset-0 z-20" @click="open = false" />
  </div>
</template>
