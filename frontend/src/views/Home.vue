<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { Users, PencilLine, CheckCircle2, Star, Plus, TrendingUp, TrendingDown, AlertTriangle, UserX } from 'lucide-vue-next'
import { call } from '../api'
import { store } from '../store'
import { t, fmtDate, fmtScore, LEVELS } from '../i18n'
import Avatar from '../components/Avatar.vue'
import Stat from '../components/Stat.vue'
import LevelChip from '../components/LevelChip.vue'
import Spark from '../components/Spark.vue'
import StateBlock from '../components/StateBlock.vue'
import ManagerPicker from '../components/ManagerPicker.vue'

const router = useRouter()
const data = ref(null)
const error = ref(null)
const loading = ref(false)
const filter = ref('all')

async function load() {
  loading.value = true
  error.value = null
  try {
    data.value = await call('get_dashboard', { evaluator: store.evaluator })
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}
onMounted(load)

function pickManager(emp) {
  store.evaluator = emp
  load()
}

const team = computed(() => {
  const list = data.value?.team || []
  if (filter.value === 'direct') return list.filter((e) => e.direct)
  if (filter.value === 'pending') return list.filter((e) => !e.last || e.last.docstatus === 0)
  if (filter.value === 'low') return list.filter((e) => e.last?.docstatus === 1 && e.last.overall_score < 2.5)
  return list
})

const levelsTotal = computed(() => Object.values(data.value?.stats?.levels || {}).reduce((a, b) => a + b, 0))

function evaluate(emp) {
  router.push({ name: 'new', query: { employee: emp.name } })
}
function open(name) {
  router.push({ name: 'evaluate', params: { name } })
}
</script>

<template>
  <StateBlock v-if="error" :error="error" @retry="load" />
  <div v-else-if="!data" class="space-y-4 pt-2">
    <div class="skeleton h-40 rounded-panel" />
    <div class="grid grid-cols-2 gap-4 lg:grid-cols-4"><div v-for="i in 4" :key="i" class="skeleton h-24 rounded-panel" /></div>
    <div class="skeleton h-80 rounded-panel" />
  </div>
  <template v-else>
    <div v-if="store.boot.is_admin" class="mb-3 flex justify-end">
      <ManagerPicker :value="data.evaluator" :label="data.evaluator_name" @pick="pickManager" />
    </div>

    <StateBlock v-if="!data.evaluator" :icon="UserX" :title="t('No employee record')" :message="t('Your user is not linked to an active Employee, so there is no team to evaluate.')" />
    <template v-else>
      <!-- hero -->
      <section class="relative overflow-hidden rounded-panel bg-gradient-to-br from-[#2d2a6e] via-brand to-[#8b7bff] p-6 text-white sm:p-8">
        <div class="pointer-events-none absolute -end-10 -top-16 h-56 w-56 rounded-full bg-white/10" />
        <div class="pointer-events-none absolute -bottom-20 end-32 h-44 w-44 rounded-full bg-white/5" />
        <div class="relative flex flex-col gap-5 sm:flex-row sm:items-end sm:justify-between">
          <div>
            <div class="text-xs font-medium uppercase tracking-widest opacity-80">{{ t('Performance Evaluation') }}</div>
            <h1 class="mt-1 text-2xl font-bold sm:text-3xl">{{ data.evaluator_name }}</h1>
            <p class="mt-2 max-w-xl text-sm opacity-85">
              {{ t('Rate your team against role-based criteria from 1 to 5.') }}
              <span class="opacity-80">{{ t('Role {0}% · Behavioral {1}%', data.settings.role_weight, data.settings.behavioral_weight) }}</span>
            </p>
          </div>
          <button v-if="data.team.length" class="btn shrink-0 bg-white text-[#2d2a6e] hover:bg-white/90" @click="router.push({ name: 'new' })">
            <Plus class="h-4 w-4" />{{ t('New Evaluation') }}
          </button>
        </div>
      </section>

      <!-- stats -->
      <section class="mt-4 grid grid-cols-2 gap-4 lg:grid-cols-4">
        <Stat :label="t('Team members')" :value="data.stats.team_size" :icon="Users" />
        <Stat :label="t('Drafts in progress')" :value="data.stats.drafts" :icon="PencilLine" />
        <Stat :label="t('Submitted this year')" :value="data.stats.submitted_this_year" :icon="CheckCircle2" />
        <Stat :label="t('Average score')" :value="data.stats.average_score ? fmtScore(data.stats.average_score) + ' / 5' : '–'" :icon="Star" />
      </section>

      <StateBlock v-if="!data.team.length" class="mt-4" :icon="Users" :title="t('No one reports to you yet')" :message="t('Ask HR to set “Reports To” on your team members’ employee records.')" />

      <section v-else class="mt-4 grid gap-4 xl:grid-cols-[minmax(0,1fr)_340px]">
        <!-- team -->
        <div class="card p-5 sm:p-6">
          <div class="mb-5 flex flex-wrap items-center justify-between gap-3">
            <h2 class="text-lg font-bold">{{ t('My Team') }}</h2>
            <div class="seg">
              <button v-for="f in [['all', 'All'], ['direct', 'Direct'], ['pending', 'Needs evaluation'], ['low', 'Below expectations']]" :key="f[0]" :class="{ on: filter === f[0] }" @click="filter = f[0]">
                {{ t(f[1]) }}
              </button>
            </div>
          </div>
          <div v-if="!team.length" class="py-10 text-center text-sm text-muted">{{ t('No team members in this view.') }}</div>
          <div class="grid gap-3 sm:grid-cols-2 2xl:grid-cols-3">
            <article v-for="e in team" :key="e.name" class="flex flex-col gap-3 rounded-3xl border border-line p-4 transition hover:-translate-y-0.5 hover:shadow-pill">
              <div class="flex items-center gap-3">
                <Avatar :name="e.employee_name" :image="e.image" />
                <div class="min-w-0 flex-1">
                  <div class="truncate font-semibold">{{ e.employee_name }}</div>
                  <div class="truncate text-xs text-muted">
                    {{ e.designation || t('No designation') }}<span v-if="!e.direct"> · {{ t('Indirect') }}</span>
                  </div>
                </div>
                <div v-if="e.last?.docstatus === 1" class="tnum text-xl font-bold" :class="`lvl-${LEVELS.find((l) => l.key === e.last.performance_level)?.n}`" style="color: var(--lc)">
                  {{ fmtScore(e.last.overall_score) }}
                </div>
              </div>

              <div class="flex flex-wrap items-center gap-2">
                <span v-if="!e.last" class="chip bg-field text-muted">{{ t('Not evaluated') }}</span>
                <span v-else-if="e.last.docstatus === 0" class="chip bg-brand/10 text-brand">
                  {{ t('Draft') }} · <span class="tnum ltr">{{ e.last.rated_count + e.last.na_count }}/{{ e.last.rated_count + e.last.na_count + e.last.pending_count }}</span>
                </span>
                <LevelChip v-else :level="e.last.performance_level" />
                <span v-if="e.trend !== null" class="chip" :class="e.trend >= 0 ? 'text-[var(--l4)]' : 'text-[var(--l1)]'">
                  <TrendingUp v-if="e.trend >= 0" class="h-3.5 w-3.5" /><TrendingDown v-else class="h-3.5 w-3.5" />
                  <span class="tnum">{{ Math.abs(e.trend).toFixed(2) }}</span>
                </span>
                <span v-if="!e.template" class="chip text-[var(--l2)]"><AlertTriangle class="h-3.5 w-3.5" />{{ t('No role template') }}</span>
              </div>

              <Spark :values="e.history.map((h) => h.score)" />
              <div v-if="e.last" class="tnum text-xs text-muted">{{ fmtDate(e.last.from_date) }} – {{ fmtDate(e.last.to_date) }}</div>

              <div class="mt-auto flex gap-2">
                <button v-if="e.last?.docstatus === 0" class="btn btn-primary btn-sm flex-1" @click="open(e.last.name)">{{ t('Continue') }}</button>
                <button v-else class="btn btn-primary btn-sm flex-1" @click="evaluate(e)">{{ t('Evaluate') }}</button>
                <button v-if="e.last?.docstatus === 1" class="btn btn-sm" @click="open(e.last.name)">{{ t('View last') }}</button>
              </div>
            </article>
          </div>
        </div>

        <!-- side -->
        <div class="space-y-4">
          <div class="card p-5">
            <div class="mb-3 flex items-center justify-between">
              <h2 class="font-bold">{{ t('Recent cycles') }}</h2>
              <router-link to="/evaluation/cycles" class="text-xs font-medium text-brand">{{ t('View all') }}</router-link>
            </div>
            <div v-if="!data.cycles.length" class="py-6 text-center text-sm text-muted">{{ t('No cycles yet.') }}</div>
            <router-link
              v-for="c in data.cycles.slice(0, 5)" :key="c.name" :to="`/evaluation/cycles/${c.name}`"
              class="mb-2 block rounded-2xl border border-line p-3 transition hover:border-brand/50"
            >
              <div class="flex items-center justify-between gap-2">
                <span class="truncate text-sm font-semibold">{{ c.cycle_name }}</span>
                <span class="chip shrink-0" :class="c.status === 'Completed' ? 'bg-[var(--l4)]/10 text-[var(--l4)]' : c.status === 'In Progress' ? 'bg-[var(--l2)]/10 text-[var(--l2)]' : 'bg-field text-muted'">{{ t(c.status) }}</span>
              </div>
              <div class="tnum mt-1 text-xs text-muted">{{ fmtDate(c.from_date) }} – {{ fmtDate(c.to_date) }}</div>
              <div class="mt-2 h-1.5 overflow-hidden rounded-full bg-field">
                <div class="h-full rounded-full bg-brand transition-all" :style="{ width: (c.total_employees ? (c.completed_count / c.total_employees) * 100 : 0) + '%' }" />
              </div>
              <div class="mt-1.5 flex justify-between text-xs text-muted">
                <span>{{ t('{0} of {1} submitted', c.completed_count || 0, c.total_employees || 0) }}</span>
                <span v-if="c.average_score" class="tnum">{{ fmtScore(c.average_score) }}</span>
              </div>
            </router-link>
          </div>

          <div v-if="levelsTotal" class="card p-5">
            <h2 class="mb-4 font-bold">{{ t("This year's distribution") }}</h2>
            <div v-for="l in LEVELS" :key="l.key" class="mb-2.5 grid grid-cols-[110px_1fr_24px] items-center gap-2 text-xs" :class="`lvl-${l.n}`">
              <span class="text-muted">{{ t(l.key) }}</span>
              <div class="h-2 overflow-hidden rounded-full bg-field">
                <div class="h-full rounded-full" style="background: var(--lc)" :style="{ width: ((data.stats.levels[l.key] || 0) / levelsTotal) * 100 + '%' }" />
              </div>
              <span class="tnum text-end font-semibold">{{ data.stats.levels[l.key] || 0 }}</span>
            </div>
          </div>
        </div>
      </section>
    </template>
  </template>
</template>
