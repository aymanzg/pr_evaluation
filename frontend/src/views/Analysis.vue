<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { BarChart3, Users, Star, TrendingUp, TrendingDown } from 'lucide-vue-next'
import { call } from '../api'
import { t, fmtScore, LEVELS } from '../i18n'
import Stat from '../components/Stat.vue'
import LevelChip from '../components/LevelChip.vue'
import StateBlock from '../components/StateBlock.vue'
import ScopeToggle from '../components/ScopeToggle.vue'
import { store } from '../store'

const router = useRouter()
const data = ref(null)
const error = ref(null)
const range = ref('year')
const section = ref('role')

function dates() {
  const y = new Date().getFullYear()
  if (range.value === 'year') return { from_date: `${y}-01-01`, to_date: `${y}-12-31` }
  if (range.value === 'last') return { from_date: `${y - 1}-01-01`, to_date: `${y - 1}-12-31` }
  return {}
}
async function load() {
  error.value = null
  data.value = null
  try {
    data.value = await call('get_analysis', { ...dates(), scope: store.boot.can_view_all ? store.scope : undefined })
  } catch (e) {
    error.value = e.message
  }
}
onMounted(load)
watch(range, load)

const strongCount = computed(() => (data.value?.levels.Outstanding || 0) + (data.value?.levels.Strong || 0))
const crit = computed(() => (data.value?.criteria || []).filter((c) => c.section === section.value && c.count))
const weakest = computed(() => crit.value.slice(0, 6))
const strongest = computed(() => [...crit.value].reverse().slice(0, 6))
const maxLevel = computed(() => Math.max(1, ...Object.values(data.value?.levels || {})))
const barColor = (v) => `var(--l${v >= 4.5 ? 5 : v >= 3.5 ? 4 : v >= 2.5 ? 3 : v >= 1.5 ? 2 : 1})`
</script>

<template>
  <div>
    <div class="mb-4 flex flex-wrap items-center gap-3">
      <h1 class="text-2xl font-bold">{{ t('Analysis') }}</h1>
      <ScopeToggle class="ms-auto" @change="load()" />
      <div class="seg bg-panel" :class="{ 'ms-auto': !store.boot.can_view_all }">
        <button v-for="r in [['year', 'This year'], ['last', 'Last year'], ['all', 'All time']]" :key="r[0]" :class="{ on: range === r[0] }" @click="range = r[0]">{{ t(r[1]) }}</button>
      </div>
    </div>
    <StateBlock v-if="error" :error="error" @retry="load" />
    <div v-else-if="!data" class="space-y-4"><div class="grid grid-cols-2 gap-4 lg:grid-cols-4"><div v-for="i in 4" :key="i" class="skeleton h-24 rounded-panel" /></div><div class="skeleton h-80 rounded-panel" /></div>
    <StateBlock v-else-if="!data.count" :icon="BarChart3" :message="t('No submitted evaluations in this period.')" />
    <template v-else>
      <section class="grid grid-cols-2 gap-4 lg:grid-cols-4">
        <Stat :label="t('Evaluated')" :value="data.count" :icon="Users" />
        <Stat :label="t('Average score')" :value="fmtScore(data.average) + ' / 5'" :icon="Star" />
        <Stat :label="t('Strong or above')" :value="strongCount" :icon="TrendingUp" />
        <Stat :label="t('Below expectations')" :value="(data.levels['Needs Improvement'] || 0) + (data.levels.Unsatisfactory || 0)" :icon="TrendingDown" />
      </section>

      <section class="mt-4 grid gap-4 lg:grid-cols-2">
        <div class="card p-6">
          <h2 class="mb-5 font-bold">{{ t('Score distribution') }}</h2>
          <div class="flex h-48 items-end gap-3">
            <div v-for="l in LEVELS" :key="l.key" class="flex flex-1 flex-col items-center gap-2" :class="`lvl-${l.n}`">
              <span class="tnum text-sm font-bold">{{ data.levels[l.key] || 0 }}</span>
              <div class="w-full max-w-[56px] rounded-t-xl transition-all" style="background: var(--lc)" :style="{ height: Math.max(4, ((data.levels[l.key] || 0) / maxLevel) * 140) + 'px' }" />
              <span class="text-center text-[11px] leading-tight text-muted">{{ t(l.key) }}</span>
            </div>
          </div>
        </div>
        <div class="card p-6">
          <h2 class="mb-4 font-bold">{{ t('By department') }}</h2>
          <div v-for="d in data.departments" :key="d.department" class="mb-3">
            <div class="mb-1 flex justify-between text-xs"><span class="truncate">{{ d.department }} <span class="text-muted">({{ d.count }})</span></span><b class="tnum">{{ fmtScore(d.average) }}</b></div>
            <div class="h-2 overflow-hidden rounded-full bg-field"><div class="h-full rounded-full" :style="{ width: (d.average / 5) * 100 + '%', background: barColor(d.average) }" /></div>
          </div>
        </div>
      </section>

      <section class="card mt-4 p-6">
        <div class="mb-4 flex flex-wrap items-center justify-between gap-2">
          <h2 class="font-bold">{{ t('Criteria') }}</h2>
          <div class="seg"><button :class="{ on: section === 'role' }" @click="section = 'role'">{{ t('Role') }}</button><button :class="{ on: section === 'behavioral' }" @click="section = 'behavioral'">{{ t('Behavioral') }}</button></div>
        </div>
        <div class="grid gap-6 lg:grid-cols-2">
          <div v-for="block in [[t('Weakest criteria'), weakest], [t('Strongest criteria'), strongest]]" :key="block[0]">
            <h3 class="mb-3 text-sm font-semibold text-muted">{{ block[0] }}</h3>
            <div v-for="c in block[1]" :key="c.criterion" class="mb-3" dir="ltr">
              <div class="mb-1 flex justify-between gap-2 text-xs"><span class="truncate">{{ c.criterion }}</span><b class="tnum shrink-0">{{ fmtScore(c.average) }}</b></div>
              <div class="h-2 overflow-hidden rounded-full bg-field"><div class="h-full rounded-full" :style="{ width: (c.average / 5) * 100 + '%', background: barColor(c.average) }" /></div>
            </div>
          </div>
        </div>
      </section>

      <section class="card mt-4 overflow-hidden">
        <h2 class="px-6 pt-5 font-bold">{{ t('Team ranking') }}</h2>
        <div class="overflow-x-auto">
          <table class="mt-2 w-full">
            <thead class="border-b border-line"><tr><th>#</th><th>{{ t('Employee') }}</th><th>{{ t('Department') }}</th><th>{{ t('Evaluator') }}</th><th class="text-end">{{ t('Role') }}</th><th class="text-end">{{ t('Behavioral') }}</th><th class="text-end">{{ t('Overall') }}</th><th>{{ t('Level') }}</th></tr></thead>
            <tbody class="divide-y divide-line">
              <tr v-for="(e, i) in data.evaluations" :key="e.name" class="cursor-pointer hover:bg-hover" @click="router.push(`/evaluation/e/${e.name}`)">
                <td class="tnum text-muted">{{ i + 1 }}</td>
                <td><div class="font-semibold">{{ e.employee_name }}</div><div class="text-xs text-muted">{{ e.designation || '' }}</div></td>
                <td class="text-xs">{{ e.department || '' }}</td>
                <td class="text-xs">{{ e.evaluator_name }}</td>
                <td class="tnum text-end">{{ fmtScore(e.role_score) }}</td>
                <td class="tnum text-end">{{ fmtScore(e.behavioral_score) }}</td>
                <td class="tnum text-end font-bold">{{ fmtScore(e.overall_score) }}</td>
                <td><LevelChip :level="e.performance_level" /></td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>
    </template>
  </div>
</template>
