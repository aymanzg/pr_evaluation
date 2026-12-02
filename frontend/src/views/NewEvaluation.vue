<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { Check, CalendarDays, Users, ClipboardCheck, ArrowLeft, ArrowRight, Loader2 } from 'lucide-vue-next'
import { call } from '../api'
import { store, toast } from '../store'
import { t, lang, fmtDate } from '../i18n'
import Avatar from '../components/Avatar.vue'
import StateBlock from '../components/StateBlock.vue'

const route = useRoute()
const router = useRouter()
const data = ref(null)
const error = ref(null)
const step = ref(1)
const busy = ref(false)

const THIS_YEAR = new Date().getFullYear()
const period = ref(`Q${Math.floor(new Date().getMonth() / 3) + 1}`)
const year = ref(THIS_YEAR)
const fromDate = ref('')
const toDate = ref('')
const cycleName = ref('')
const nameTouched = ref(false)
const picks = ref({}) // employee -> { on, template }

const PERIOD_GROUPS = [
  ['Quarters', ['Q1', 'Q2', 'Q3', 'Q4']],
  ['Halves', ['H1', 'H2']],
  ['Year', ['Full Year', 'Custom']],
]
const RANGES = { Q1: [0, 2], Q2: [3, 5], Q3: [6, 8], Q4: [9, 11], H1: [0, 5], H2: [6, 11], 'Full Year': [0, 11] }
const pad = (n) => String(n).padStart(2, '0')
function rangeOf(p, y) {
  const r = RANGES[p]
  if (!r) return null
  const last = new Date(y, r[1] + 1, 0).getDate()
  return [`${y}-${pad(r[0] + 1)}-01`, `${y}-${pad(r[1] + 1)}-${pad(last)}`]
}
function monthSpan(p) {
  const r = RANGES[p]
  if (!r) return t('Pick dates')
  const f = new Intl.DateTimeFormat(lang.value === 'ar' ? 'ar-u-ca-gregory-nu-latn' : 'en', { month: 'short' })
  const m = (i) => f.format(new Date(2026, i, 1))
  return `${m(r[0])} – ${m(r[1])}`
}
const today = new Date().toISOString().slice(0, 10)
const notEnded = computed(() => period.value !== 'Custom' && toDate.value > today)

async function load() {
  try {
    data.value = await call('get_dashboard', { evaluator: store.evaluator })
    const only = route.query.employee
    for (const e of data.value.team) {
      const busyDraft = e.last && e.last.docstatus === 0
      picks.value[e.name] = {
        on: !busyDraft && (only ? e.name === only : e.direct),
        template: e.template || '',
        basis: 'Role',
      }
    }
    setPeriod(period.value)
  } catch (e) {
    error.value = e.message
  }
}
onMounted(load)

function setPeriod(p) {
  period.value = p
  const r = rangeOf(p, year.value)
  if (r) [fromDate.value, toDate.value] = r
  if (!nameTouched.value) {
    cycleName.value = r ? `${t(p)} ${year.value}` : `${t('Custom')} — ${fmtDate(fromDate.value)} → ${fmtDate(toDate.value)}`
  }
}
function setYear(y) {
  year.value = y
  setPeriod(period.value)
}
function editDates() {
  period.value = 'Custom'
  if (!nameTouched.value) cycleName.value = `${t('Custom')} — ${fmtDate(fromDate.value)} → ${fmtDate(toDate.value)}`
}
watch(lang, () => setPeriod(period.value))

const selected = computed(() => (data.value?.team || []).filter((e) => picks.value[e.name]?.on))
const missingTemplate = computed(() => selected.value.filter((e) => picks.value[e.name].basis === 'Role' && !picks.value[e.name].template))
const periodOk = computed(() => fromDate.value && toDate.value && fromDate.value <= toDate.value && cycleName.value.trim())
const days = computed(() => {
  if (!fromDate.value || !toDate.value) return 0
  return Math.round((new Date(toDate.value) - new Date(fromDate.value)) / 86400000) + 1
})

function selectAll(on) {
  for (const e of data.value.team) {
    if (!(e.last && e.last.docstatus === 0)) picks.value[e.name].on = on
  }
}

function next() {
  if (step.value === 2) {
    if (!selected.value.length) return toast(t('Select at least one employee.'), 'warn')
    if (missingTemplate.value.length) return toast(t('Choose a role template for every selected employee.'), 'warn')
  }
  step.value++
}

async function start() {
  busy.value = true
  try {
    const res = await call('start_cycle', {
      cycle_name: cycleName.value.trim(),
      period: period.value,
      period_year: period.value === 'Custom' ? null : year.value,
      from_date: fromDate.value,
      to_date: toDate.value,
      evaluator: store.evaluator,
      employees: selected.value.map((e) => ({ employee: e.name, template: picks.value[e.name].template, evaluation_basis: picks.value[e.name].basis })),
    })
    if (res.skipped?.length) toast(`${t('Some employees were skipped')}: ${res.skipped.join(' · ')}`, 'warn')
    toast(t('{0} evaluation(s) created', res.created))
    if (res.created === 1 && res.first_evaluation) router.replace({ name: 'evaluate', params: { name: res.first_evaluation } })
    else router.replace(`/evaluation/cycles/${res.cycle}`)
  } catch (e) {
    toast(e.message, 'error')
  } finally {
    busy.value = false
  }
}

const roleTemplates = computed(() => (store.boot.templates || []).filter((x) => x.template_type === 'Role'))
const STEPS = [
  [1, 'Evaluation period', CalendarDays],
  [2, 'Who are you evaluating?', Users],
  [3, 'Review', ClipboardCheck],
]
</script>

<template>
  <StateBlock v-if="error" :error="error" @retry="load" />
  <div v-else-if="!data" class="mx-auto max-w-3xl space-y-4 pt-2"><div class="skeleton h-24 rounded-panel" /><div class="skeleton h-96 rounded-panel" /></div>
  <div v-else class="mx-auto max-w-3xl">
    <div class="mb-4 flex items-center gap-3">
      <button class="icon-btn" @click="router.back()"><ArrowRight v-if="lang === 'ar'" class="h-5 w-5" /><ArrowLeft v-else class="h-5 w-5" /></button>
      <h1 class="text-2xl font-bold">{{ t('New Evaluation') }}</h1>
    </div>

    <!-- stepper -->
    <ol class="card mb-4 flex items-center gap-2 p-3 sm:p-4">
      <li v-for="(s, i) in STEPS" :key="s[0]" class="flex flex-1 items-center gap-2">
        <span
          class="grid h-9 w-9 shrink-0 place-items-center rounded-full text-sm font-bold transition"
          :class="step > s[0] ? 'bg-[var(--l4)] text-white' : step === s[0] ? 'bg-brand text-white' : 'bg-field text-muted'"
        >
          <Check v-if="step > s[0]" class="h-4 w-4" /><span v-else>{{ s[0] }}</span>
        </span>
        <span class="hidden truncate text-sm font-medium sm:block" :class="step === s[0] ? 'text-ink' : 'text-muted'">{{ t(s[1]) }}</span>
        <span v-if="i < STEPS.length - 1" class="mx-1 h-px flex-1 bg-line" />
      </li>
    </ol>

    <!-- step 1 -->
    <section v-if="step === 1" class="card p-5 sm:p-6">
      <div class="mb-5 flex flex-wrap items-center justify-between gap-3">
        <h2 class="text-lg font-bold">{{ t('Evaluation period') }}</h2>
        <div class="seg">
          <button v-for="y in [THIS_YEAR - 1, THIS_YEAR]" :key="y" class="tnum" :class="{ on: year === y }" @click="setYear(y)">{{ y }}</button>
        </div>
      </div>
      <div class="space-y-4">
        <div v-for="g in PERIOD_GROUPS" :key="g[0]">
          <p class="mb-2 text-xs font-semibold text-muted">{{ t(g[0]) }}</p>
          <div class="grid gap-2" :class="g[1].length === 4 ? 'grid-cols-2 sm:grid-cols-4' : 'grid-cols-2'">
            <button
              v-for="p in g[1]" :key="p" @click="setPeriod(p)"
              class="rounded-2xl border-2 px-4 py-3 text-start transition"
              :class="period === p ? 'border-brand bg-brand/5' : 'border-line hover:border-brand/40'"
            >
              <div class="text-sm font-bold">{{ t(p) }}</div>
              <div class="mt-0.5 text-xs text-muted">{{ monthSpan(p) }}</div>
            </button>
          </div>
        </div>
      </div>
      <div class="mt-5 grid gap-4 sm:grid-cols-2">
        <label><span class="label">{{ t('From date') }}</span><input type="date" class="input" v-model="fromDate" @input="editDates" /></label>
        <label><span class="label">{{ t('To date') }}</span><input type="date" class="input" v-model="toDate" @input="editDates" /></label>
      </div>
      <label class="mt-4 block">
        <span class="label">{{ t('Cycle name') }}</span>
        <input class="input" v-model="cycleName" @input="nameTouched = true" />
      </label>
      <p v-if="days" class="tnum mt-3 text-xs text-muted">
        {{ days }} {{ lang === 'ar' ? 'يوماً' : 'days' }}<span v-if="notEnded" class="text-[var(--l2)]"> · {{ t('This period has not ended yet.') }}</span>
      </p>
    </section>

    <!-- step 2 -->
    <section v-if="step === 2" class="card p-6">
      <div class="mb-4 flex flex-wrap items-center justify-between gap-2">
        <h2 class="text-lg font-bold">{{ t('Who are you evaluating?') }}</h2>
        <div class="flex gap-2 text-xs font-medium">
          <button class="text-brand" @click="selectAll(true)">{{ t('Select all') }}</button><span class="text-muted">·</span>
          <button class="text-brand" @click="selectAll(false)">{{ t('Clear') }}</button>
        </div>
      </div>
      <div class="divide-y divide-line overflow-hidden rounded-2xl border border-line">
        <label
          v-for="e in data.team" :key="e.name"
          class="grid cursor-pointer grid-cols-[auto_1fr] items-center gap-3 p-3 sm:grid-cols-[auto_minmax(0,1fr)_auto_210px]"
          :class="e.last && e.last.docstatus === 0 ? 'cursor-not-allowed opacity-50' : picks[e.name].on ? 'bg-brand/5' : 'hover:bg-hover'"
        >
          <input type="checkbox" class="h-4 w-4 accent-[#4f3ff0]" v-model="picks[e.name].on" :disabled="e.last && e.last.docstatus === 0" />
          <span class="flex min-w-0 items-center gap-3">
            <Avatar :name="e.employee_name" :image="e.image" size="sm" />
            <span class="min-w-0">
              <span class="block text-sm font-semibold leading-tight">{{ e.employee_name }}</span>
              <span class="block text-xs text-muted">
                {{ e.designation || t('No designation') }}
                <span v-if="e.last && e.last.docstatus === 0" class="text-[var(--l2)]"> · {{ t('Has an open draft') }}</span>
              </span>
            </span>
          </span>
          <div class="seg col-span-2 justify-self-start sm:col-span-1" @click.stop.prevent>
            <button type="button" :class="{ on: picks[e.name].basis === 'Role' }" :disabled="e.last && e.last.docstatus === 0" @click="picks[e.name].basis = 'Role'">{{ t('By role') }}</button>
            <button type="button" :class="{ on: picks[e.name].basis === 'Projects' }" :disabled="e.last && e.last.docstatus === 0" @click="picks[e.name].basis = 'Projects'">{{ t('By projects') }}</button>
          </div>
          <span v-if="picks[e.name].basis === 'Projects'" class="col-span-2 text-xs text-muted sm:col-span-1">{{ t('Add the projects inside the evaluation — from ERPNext or manually.') }}</span>
          <select v-else
            v-model="picks[e.name].template" :disabled="e.last && e.last.docstatus === 0"
            class="input col-span-2 h-9 sm:col-span-1" :class="picks[e.name].on && !picks[e.name].template ? 'border-[var(--l2)]' : ''" @click.stop
          >
            <option value="">{{ t('Choose template') }}</option>
            <option v-for="tp in roleTemplates" :key="tp.name" :value="tp.name">{{ tp.name }}</option>
          </select>
        </label>
      </div>
      <p class="mt-3 text-xs text-muted">{{ t('Each evaluation uses the role criteria or the employee’s projects, plus the general behavioral factors.') }}</p>
    </section>

    <!-- step 3 -->
    <section v-if="step === 3" class="card p-6">
      <h2 class="mb-4 text-lg font-bold">{{ t('Review') }}</h2>
      <dl class="grid gap-3 rounded-2xl bg-field p-4 text-sm sm:grid-cols-3">
        <div><dt class="text-xs text-muted">{{ t('Cycle name') }}</dt><dd class="font-semibold">{{ cycleName }}</dd></div>
        <div><dt class="text-xs text-muted">{{ t('Period') }}</dt><dd class="tnum font-semibold">{{ fmtDate(fromDate) }} – {{ fmtDate(toDate) }}</dd></div>
        <div><dt class="text-xs text-muted">{{ t('Team members') }}</dt><dd class="font-semibold">{{ t('{0} employees selected', selected.length) }}</dd></div>
      </dl>
      <ul class="mt-4 space-y-2">
        <li v-for="e in selected" :key="e.name" class="flex items-center gap-3 rounded-2xl border border-line p-3">
          <Avatar :name="e.employee_name" :image="e.image" size="sm" />
          <span class="min-w-0 flex-1 truncate text-sm font-semibold">{{ e.employee_name }}</span>
          <span class="chip bg-brand/10 text-brand">{{ picks[e.name].basis === 'Projects' ? t('By projects') : picks[e.name].template }}</span>
        </li>
      </ul>
    </section>

    <!-- footer -->
    <div class="mt-4 flex items-center justify-between gap-3">
      <button v-if="step > 1" class="btn" @click="step--">{{ t('Back') }}</button><span v-else />
      <button v-if="step < 3" class="btn btn-primary" :disabled="step === 1 && !periodOk" @click="next">
        {{ t('Next') }}<ArrowLeft v-if="lang === 'ar'" class="h-4 w-4" /><ArrowRight v-else class="h-4 w-4" />
      </button>
      <button v-else class="btn btn-primary" :disabled="busy" @click="start">
        <Loader2 v-if="busy" class="h-4 w-4 animate-spin" />{{ t('Start evaluation') }}
      </button>
    </div>
  </div>
</template>
