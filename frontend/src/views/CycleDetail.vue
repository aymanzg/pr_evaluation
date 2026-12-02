<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ArrowLeft, ArrowRight, UserPlus, Trash2, X, Pencil } from 'lucide-vue-next'
import { call } from '../api'
import { store, toast, confirmDialog } from '../store'
import { t, lang, fmtDate, fmtScore } from '../i18n'
import Avatar from '../components/Avatar.vue'
import LevelChip from '../components/LevelChip.vue'
import StateBlock from '../components/StateBlock.vue'
import ScoreRing from '../components/ScoreRing.vue'
import Modal from '../components/Modal.vue'

const route = useRoute()
const router = useRouter()
const cyc = ref(null)
const error = ref(null)
const addOpen = ref(false)
const team = ref([])
const picks = ref({})
const editOpen = ref(false)
const form = ref({})

async function load() {
  error.value = null
  try {
    cyc.value = await call('get_cycle', { name: route.params.name })
  } catch (e) {
    error.value = e.message
  }
}
onMounted(load)

async function openAdd() {
  const d = await call('get_dashboard', { evaluator: cyc.value.evaluator !== store.boot.employee ? cyc.value.evaluator : null })
  const inCycle = new Set(cyc.value.employees.map((e) => e.employee))
  team.value = d.team.filter((e) => !inCycle.has(e.name))
  picks.value = Object.fromEntries(team.value.map((e) => [e.name, { on: false, template: e.template || '', basis: 'Role' }]))
  if (!team.value.length) return toast(t('Everyone in your team is already in this cycle.'), 'warn')
  addOpen.value = true
}
async function add() {
  const rows = team.value.filter((e) => picks.value[e.name].on).map((e) => ({ employee: e.name, template: picks.value[e.name].template, evaluation_basis: picks.value[e.name].basis }))
  if (!rows.length) return toast(t('Select at least one employee.'), 'warn')
  if (rows.some((r) => r.evaluation_basis === 'Role' && !r.template)) return toast(t('Choose a role template for every selected employee.'), 'warn')
  try {
    cyc.value = await call('add_cycle_employees', { name: cyc.value.name, employees: rows })
    addOpen.value = false
  } catch (e) {
    toast(e.message, 'error')
  }
}
async function removeRow(r) {
  if (!(await confirmDialog(t('Remove this employee from the cycle? Their draft evaluation will be deleted.'), { danger: true, okLabel: t('Remove') }))) return
  try {
    cyc.value = await call('remove_cycle_employee', { name: cyc.value.name, row: r.row })
  } catch (e) {
    toast(e.message, 'error')
  }
}
async function del() {
  if (!(await confirmDialog(t('Delete this cycle and its draft evaluations?'), { danger: true, okLabel: t('Delete') }))) return
  try {
    await call('delete_cycle', { name: cyc.value.name })
    router.replace('/evaluation/cycles')
  } catch (e) {
    toast(e.message, 'error')
  }
}
function openEdit() {
  form.value = { cycle_name: cyc.value.cycle_name, from_date: cyc.value.from_date, to_date: cyc.value.to_date }
  editOpen.value = true
}
async function saveEdit() {
  try {
    const datesChanged = form.value.from_date !== cyc.value.from_date || form.value.to_date !== cyc.value.to_date
    cyc.value = await call('update_cycle', {
      name: cyc.value.name, cycle_name: form.value.cycle_name,
      from_date: datesChanged ? form.value.from_date : null, to_date: datesChanged ? form.value.to_date : null,
    })
    editOpen.value = false
    toast(t('Saved'))
  } catch (e) {
    toast(e.message, 'error')
  }
}
const pct = computed(() => (cyc.value?.total_employees ? Math.round((cyc.value.completed_count / cyc.value.total_employees) * 100) : 0))
</script>

<template>
  <StateBlock v-if="error" :error="error" @retry="load" />
  <div v-else-if="!cyc" class="space-y-4 pt-2"><div class="skeleton h-40 rounded-panel" /><div class="skeleton h-80 rounded-panel" /></div>
  <div v-else>
    <header class="card mb-4 flex flex-wrap items-center gap-5 p-5 sm:p-6">
      <button class="icon-btn" @click="router.push('/evaluation/cycles')"><ArrowRight v-if="lang === 'ar'" class="h-5 w-5" /><ArrowLeft v-else class="h-5 w-5" /></button>
      <div class="min-w-0 flex-1">
        <h1 class="text-xl font-bold">{{ cyc.cycle_name }}</h1>
        <p class="tnum mt-1 text-sm text-muted">{{ fmtDate(cyc.from_date) }} – {{ fmtDate(cyc.to_date) }} · {{ cyc.evaluator_name }}</p>
        <div class="mt-3 flex max-w-md items-center gap-3">
          <div class="h-2 flex-1 overflow-hidden rounded-full bg-field"><div class="h-full rounded-full bg-brand" :style="{ width: pct + '%' }" /></div>
          <span class="text-xs text-muted">{{ t('{0} of {1} submitted', cyc.completed_count, cyc.total_employees) }}</span>
        </div>
      </div>
      <ScoreRing v-if="cyc.average_score" :score="cyc.average_score" :size="96" :stroke="9" />
      <div v-if="cyc.can_edit" class="flex flex-wrap gap-2">
        <button class="btn btn-sm" @click="openEdit"><Pencil class="h-4 w-4" />{{ t('Edit') }}</button>
        <button class="btn btn-sm" @click="openAdd"><UserPlus class="h-4 w-4" />{{ t('Add employees') }}</button>
        <button v-if="!cyc.completed_count" class="btn btn-sm btn-danger" @click="del"><Trash2 class="h-4 w-4" />{{ t('Delete cycle') }}</button>
      </div>
    </header>

    <div class="card overflow-hidden">
      <div class="overflow-x-auto">
        <table class="w-full">
          <thead class="border-b border-line">
            <tr><th>{{ t('Employee') }}</th><th>{{ t('Evaluate by') }}</th><th>{{ t('Progress') }}</th><th>{{ t('Status') }}</th><th class="text-end">{{ t('Score') }}</th><th /></tr>
          </thead>
          <tbody class="divide-y divide-line">
            <tr v-for="r in cyc.employees" :key="r.row" class="hover:bg-hover" :class="r.evaluation ? 'cursor-pointer' : ''" @click="r.evaluation && router.push(`/evaluation/e/${r.evaluation}`)">
              <td>
                <div class="flex items-center gap-3">
                  <Avatar :name="r.employee_name" :image="r.image" size="sm" />
                  <div class="min-w-0"><div class="truncate font-semibold">{{ r.employee_name }}</div><div class="truncate text-xs text-muted">{{ r.designation || '' }}</div></div>
                </div>
              </td>
              <td class="whitespace-nowrap text-xs">{{ r.evaluation_basis === 'Projects' ? t('By projects') : r.template }}</td>
              <td class="min-w-[120px]">
                <template v-if="r.ev">
                  <div class="h-1.5 overflow-hidden rounded-full bg-field">
                    <div class="h-full rounded-full bg-brand" :style="{ width: ((r.ev.rated_count + r.ev.na_count) / (r.ev.rated_count + r.ev.na_count + r.ev.pending_count || 1)) * 100 + '%' }" />
                  </div>
                  <div class="tnum mt-1 text-[11px] text-muted">{{ r.ev.rated_count + r.ev.na_count }}/{{ r.ev.rated_count + r.ev.na_count + r.ev.pending_count }}</div>
                </template>
              </td>
              <td class="whitespace-nowrap">
                <LevelChip v-if="r.ev?.docstatus === 1" :level="r.ev.performance_level" />
                <span v-else-if="r.ev?.docstatus === 2" class="chip bg-[var(--l1)]/10 text-[var(--l1)]">{{ t('Cancelled') }}</span>
                <span v-else-if="r.ev" class="chip bg-brand/10 text-brand">{{ t('Draft') }}</span>
              </td>
              <td class="tnum text-end font-bold">{{ r.ev ? fmtScore(r.ev.overall_score) : '' }}</td>
              <td class="w-10 text-end">
                <button v-if="cyc.can_edit && r.ev?.docstatus !== 1" class="icon-btn" @click.stop="removeRow(r)"><X class="h-4 w-4" /></button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <Modal v-if="addOpen" :title="t('Add employees')" wide @close="addOpen = false">
      <div class="divide-y divide-line overflow-hidden rounded-2xl border border-line">
        <label v-for="e in team" :key="e.name" class="grid cursor-pointer grid-cols-[auto_1fr_auto_200px] items-center gap-3 p-3 hover:bg-hover">
          <input type="checkbox" class="h-4 w-4 accent-[#4f3ff0]" v-model="picks[e.name].on" />
          <span class="min-w-0"><span class="block truncate text-sm font-semibold">{{ e.employee_name }}</span><span class="block truncate text-xs text-muted">{{ e.designation || t('No designation') }}</span></span>
          <div class="seg" @click.stop.prevent>
            <button type="button" :class="{ on: picks[e.name].basis === 'Role' }" @click="picks[e.name].basis = 'Role'">{{ t('By role') }}</button>
            <button type="button" :class="{ on: picks[e.name].basis === 'Projects' }" @click="picks[e.name].basis = 'Projects'">{{ t('By projects') }}</button>
          </div>
          <span v-if="picks[e.name].basis === 'Projects'" />
          <select v-else v-model="picks[e.name].template" class="input h-9" @click.stop>
            <option value="">{{ t('Choose template') }}</option>
            <option v-for="tp in store.boot.templates.filter((x) => x.template_type === 'Role')" :key="tp.name" :value="tp.name">{{ tp.name }}</option>
          </select>
        </label>
      </div>
      <template #footer>
        <button class="btn" @click="addOpen = false">{{ t('Cancel') }}</button>
        <button class="btn btn-primary" @click="add">{{ t('Add') }}</button>
      </template>
    </Modal>

    <Modal v-if="editOpen" :title="t('Edit')" @close="editOpen = false">
      <label class="block"><span class="label">{{ t('Cycle name') }}</span><input v-model="form.cycle_name" class="input" /></label>
      <div class="mt-3 grid grid-cols-2 gap-3">
        <label><span class="label">{{ t('From date') }}</span><input type="date" v-model="form.from_date" class="input" :disabled="cyc.completed_count > 0" /></label>
        <label><span class="label">{{ t('To date') }}</span><input type="date" v-model="form.to_date" class="input" :disabled="cyc.completed_count > 0" /></label>
      </div>
      <template #footer>
        <button class="btn" @click="editOpen = false">{{ t('Cancel') }}</button>
        <button class="btn btn-primary" @click="saveEdit">{{ t('Save') }}</button>
      </template>
    </Modal>
  </div>
</template>
