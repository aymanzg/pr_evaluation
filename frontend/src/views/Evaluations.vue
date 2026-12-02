<script setup>
import { ref, watch, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { Search, Loader2 } from 'lucide-vue-next'
import { call } from '../api'
import { t, fmtDate, fmtScore, LEVELS } from '../i18n'
import Avatar from '../components/Avatar.vue'
import LevelChip from '../components/LevelChip.vue'
import StateBlock from '../components/StateBlock.vue'
import ScopeToggle from '../components/ScopeToggle.vue'
import { store } from '../store'

const router = useRouter()
const rows = ref(null)
const error = ref(null)
const status = ref('')
const level = ref('')
const search = ref('')
const more = ref(false)
const loading = ref(false)
const PAGE = 40
let timer

async function load(append = false) {
  loading.value = true
  error.value = null
  try {
    const res = await call('list_evaluations', {
      status: status.value, level: level.value, search: search.value,
      start: append ? rows.value.length : 0, page_length: PAGE,
      scope: store.boot.can_view_all ? store.scope : undefined,
    })
    rows.value = append ? [...rows.value, ...res] : res
    more.value = res.length === PAGE
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}
onMounted(load)
watch([status, level], () => load())
watch(search, () => {
  clearTimeout(timer)
  timer = setTimeout(load, 300)
})
</script>

<template>
  <div>
    <div class="mb-4 flex flex-wrap items-center gap-3">
      <h1 class="text-2xl font-bold">{{ t('All Evaluations') }}</h1>
      <div class="ms-auto flex flex-wrap items-center gap-2">
        <ScopeToggle @change="load()" />
        <div class="relative">
          <Search class="pointer-events-none absolute start-3 top-3 h-4 w-4 text-muted" />
          <input v-model="search" class="input w-56 bg-panel ps-9" :placeholder="t('Search employee…')" />
        </div>
        <select v-model="level" class="input w-auto bg-panel">
          <option value="">{{ t('Level') }}: {{ t('All') }}</option>
          <option v-for="l in LEVELS" :key="l.key" :value="l.key">{{ t(l.key) }}</option>
        </select>
        <div class="seg bg-panel">
          <button v-for="s in [['', 'All'], ['draft', 'Draft'], ['submitted', 'Submitted'], ['cancelled', 'Cancelled']]" :key="s[0]" :class="{ on: status === s[0] }" @click="status = s[0]">{{ t(s[1]) }}</button>
        </div>
      </div>
    </div>

    <StateBlock v-if="error" :error="error" @retry="load()" />
    <div v-else-if="!rows" class="skeleton h-96 rounded-panel" />
    <StateBlock v-else-if="!rows.length" :message="t('No evaluations found.')" />
    <div v-else class="card overflow-hidden">
      <div class="overflow-x-auto">
        <table class="w-full">
          <thead class="border-b border-line">
            <tr><th>{{ t('Employee') }}</th><th>{{ t('Period') }}</th><th>{{ t('Evaluator') }}</th><th>{{ t('Status') }}</th><th class="text-end">{{ t('Score') }}</th></tr>
          </thead>
          <tbody class="divide-y divide-line">
            <tr v-for="r in rows" :key="r.name" class="cursor-pointer hover:bg-hover" @click="router.push(`/evaluation/e/${r.name}`)">
              <td>
                <div class="flex items-center gap-3">
                  <Avatar :name="r.employee_name" :image="r.image" size="sm" />
                  <div class="min-w-0"><div class="truncate font-semibold">{{ r.employee_name }}</div><div class="truncate text-xs text-muted">{{ r.designation || '' }}</div></div>
                </div>
              </td>
              <td class="tnum whitespace-nowrap text-xs text-muted">{{ fmtDate(r.from_date) }} – {{ fmtDate(r.to_date) }}</td>
              <td class="whitespace-nowrap text-xs">{{ r.evaluator_name }}</td>
              <td class="whitespace-nowrap">
                <LevelChip v-if="r.docstatus === 1" :level="r.performance_level" />
                <span v-else-if="r.docstatus === 2" class="chip bg-[var(--l1)]/10 text-[var(--l1)]">{{ t('Cancelled') }}</span>
                <span v-else class="chip bg-brand/10 text-brand">{{ t('Draft') }}</span>
              </td>
              <td class="tnum text-end font-bold">{{ fmtScore(r.overall_score) }}</td>
            </tr>
          </tbody>
        </table>
      </div>
      <div v-if="more" class="border-t border-line p-3 text-center">
        <button class="btn btn-sm" :disabled="loading" @click="load(true)"><Loader2 v-if="loading" class="h-4 w-4 animate-spin" />{{ t('Load more') }}</button>
      </div>
    </div>
  </div>
</template>
