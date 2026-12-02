<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { Plus, CalendarRange } from 'lucide-vue-next'
import { call } from '../api'
import { store } from '../store'
import { t, fmtDate, fmtScore } from '../i18n'
import StateBlock from '../components/StateBlock.vue'
import ScopeToggle from '../components/ScopeToggle.vue'

const router = useRouter()
const rows = ref(null)
const error = ref(null)
const status = ref('')

async function load() {
  error.value = null
  try {
    rows.value = await call('list_cycles', { scope: store.boot.can_view_all ? store.scope : undefined })
  } catch (e) {
    error.value = e.message
  }
}
onMounted(load)
const shown = computed(() => (rows.value || []).filter((r) => !status.value || r.status === status.value))
const tone = (s) => (s === 'Completed' ? 'bg-[var(--l4)]/10 text-[var(--l4)]' : s === 'In Progress' ? 'bg-[var(--l2)]/10 text-[var(--l2)]' : 'bg-field text-muted')
</script>

<template>
  <div>
    <div class="mb-4 flex flex-wrap items-center gap-3">
      <h1 class="text-2xl font-bold">{{ t('Cycles') }}</h1>
      <div class="ms-auto flex flex-wrap items-center gap-2">
        <ScopeToggle @change="load()" />
        <div class="seg bg-panel">
          <button v-for="s in [['', 'All'], ['In Progress', 'In Progress'], ['Completed', 'Completed'], ['Draft', 'Draft']]" :key="s[0]" :class="{ on: status === s[0] }" @click="status = s[0]">{{ t(s[1]) }}</button>
        </div>
        <button v-if="store.boot.has_team || store.boot.is_admin" class="btn btn-primary" @click="router.push('/evaluation/new')"><Plus class="h-4 w-4" />{{ t('New Evaluation') }}</button>
      </div>
    </div>
    <StateBlock v-if="error" :error="error" @retry="load" />
    <div v-else-if="!rows" class="grid gap-4 md:grid-cols-2 xl:grid-cols-3"><div v-for="i in 3" :key="i" class="skeleton h-40 rounded-panel" /></div>
    <StateBlock v-else-if="!shown.length" :icon="CalendarRange" :message="t('No cycles found.')" />
    <div v-else class="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
      <router-link v-for="c in shown" :key="c.name" :to="`/evaluation/cycles/${c.name}`" class="card block p-5 transition hover:-translate-y-0.5 hover:shadow-pill">
        <div class="flex items-start justify-between gap-2">
          <div class="min-w-0">
            <h3 class="truncate font-bold">{{ c.cycle_name }}</h3>
            <p class="truncate text-xs text-muted">{{ c.evaluator_name }}</p>
          </div>
          <span class="chip shrink-0" :class="tone(c.status)">{{ t(c.status) }}</span>
        </div>
        <p class="tnum mt-3 text-xs text-muted">{{ fmtDate(c.from_date) }} – {{ fmtDate(c.to_date) }}</p>
        <div class="mt-3 h-2 overflow-hidden rounded-full bg-field">
          <div class="h-full rounded-full bg-brand" :style="{ width: (c.total_employees ? (c.completed_count / c.total_employees) * 100 : 0) + '%' }" />
        </div>
        <div class="mt-2 flex justify-between text-xs">
          <span class="text-muted">{{ t('{0} of {1} submitted', c.completed_count || 0, c.total_employees || 0) }}</span>
          <span v-if="c.average_score" class="tnum font-bold">{{ fmtScore(c.average_score) }} / 5</span>
        </div>
      </router-link>
    </div>
  </div>
</template>
