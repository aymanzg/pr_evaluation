<script setup>
import { ref, computed, onMounted, onBeforeUnmount, nextTick } from 'vue'
import { useRoute, useRouter, onBeforeRouteLeave } from 'vue-router'
import {
  ArrowLeft, ArrowRight, Printer, MoreHorizontal, Trash2, Ban, Replace, CheckCircle2, Circle, Loader2,
  ChevronDown, Plus, X, Download, Cloud as CloudCheck, CloudUpload, Lock, SkipForward, Info,
} from 'lucide-vue-next'
import { call } from '../api'
import { store, toast, confirmDialog } from '../store'
import { t, lang, fmtDate, fmtScore, levelFor, SCALE } from '../i18n'
import Avatar from '../components/Avatar.vue'
import ScoreRing from '../components/ScoreRing.vue'
import LevelChip from '../components/LevelChip.vue'
import StateBlock from '../components/StateBlock.vue'
import Modal from '../components/Modal.vue'
import PointPicker from '../components/PointPicker.vue'
import ProjectsBoard from '../components/ProjectsBoard.vue'
import { rowKey } from '../rowkey'

const route = useRoute()
const router = useRouter()
const doc = ref(null)
const error = ref(null)
const tab = ref('role')
const menu = ref(false)
const showScale = ref(false)
const templateModal = ref(false)
const templateMode = ref('change') // change | basis
const newTemplate = ref('')
const submitting = ref(false)

// ---------------------------------------------------------------- load / save
let version = 0
let savedVersion = 0
let saving = null
let timer = null
const saveState = ref('saved') // saved | dirty | saving | error

async function load() {
  error.value = null
  try {
    doc.value = await call('get_evaluation', { name: route.params.name })
    newTemplate.value = doc.value.template
  } catch (e) {
    error.value = e.message
  }
}
onMounted(load)

function payload() {
  const d = doc.value
  return {
    ratings: [...d.role_criteria, ...d.behavioral_criteria].map((r) => ({ name: r.name, rating: r.rating || '', evidence: r.evidence || '' })),
    strength_points: d.strength_points || [],
    improvement_points: d.improvement_points || [],
    strengths: d.strengths || '',
    development_areas: d.development_areas || '',
    manager_comments: d.manager_comments || '',
    action_plan: d.action_plan,
    project_tasks: (d.project_tasks || []).map(({ _k, name, ...rest }) => rest),
  }
}

const isProjects = computed(() => doc.value?.evaluation_basis === 'Projects')
const jobRows = computed(() => (isProjects.value ? doc.value.project_tasks : doc.value.role_criteria) || [])
const jobLabel = (r) => (r.task ? `${r.project} — ${r.task}` : r.criterion)

function touch() {
  version++
  saveState.value = 'dirty'
  clearTimeout(timer)
  timer = setTimeout(save, 1200)
}

async function save() {
  clearTimeout(timer)
  if (!doc.value?.can_edit) return
  if (saving) {
    await saving
    if (savedVersion === version) return
  }
  const v = version
  saveState.value = 'saving'
  saving = call('save_evaluation', { name: doc.value.name, data: payload() })
    .then((res) => {
      savedVersion = v
      if (v === version) {
        // nothing changed while saving: adopt the server state (scores, generated action rows)
        doc.value = res
        saveState.value = 'saved'
      } else {
        for (const k of ['role_score', 'behavioral_score', 'overall_score', 'overall_percentage', 'performance_level', 'modified'])
          doc.value[k] = res[k]
      }
    })
    .catch((e) => {
      saveState.value = 'error'
      toast(e.message, 'error')
    })
    .finally(() => {
      saving = null
    })
  return saving
}

function beforeUnload(e) {
  if (saveState.value === 'dirty' || saveState.value === 'saving') {
    e.preventDefault()
    e.returnValue = ''
  }
}
window.addEventListener('beforeunload', beforeUnload)
onBeforeUnmount(() => window.removeEventListener('beforeunload', beforeUnload))
onBeforeRouteLeave(async () => {
  if (saveState.value === 'dirty' || saveState.value === 'saving') await save()
})

// ---------------------------------------------------------------- scoring (client mirror of the server logic)
const threshold = computed(() => store.boot.settings.low_score_threshold || 2)
const val = (r) => (/^[1-5]$/.test(r.rating || '') ? Number(r.rating) : null)

function sectionScore(rows) {
  let tw = 0
  let tot = 0
  for (const r of rows || []) {
    const v = val(r)
    if (v === null) continue
    const w = Number(r.weight) || 1
    tw += w
    tot += v * w
  }
  return tw ? tot / tw : 0
}

const live = computed(() => {
  const d = doc.value
  if (!d) return {}
  const role = sectionScore(jobRows.value)
  const beh = sectionScore(d.behavioral_criteria)
  let rw = Number(d.role_weight) || store.boot.settings.role_weight
  let bw = Number(d.behavioral_weight) || store.boot.settings.behavioral_weight
  if (!d.behavioral_criteria.length) {
    rw = 100
    bw = 0
  }
  const parts = []
  if (role) parts.push([role, rw])
  if (beh) parts.push([beh, bw])
  const ws = parts.reduce((a, p) => a + p[1], 0)
  const overall = ws ? parts.reduce((a, p) => a + p[0] * p[1], 0) / ws : 0
  const all = [...jobRows.value, ...d.behavioral_criteria]
  const answered = all.filter((r) => r.rating).length
  return { role, beh, overall, rw, bw, total: all.length, answered, level: levelFor(overall) }
})

const checks = computed(() => {
  const d = doc.value
  if (!d) return []
  const all = [...jobRows.value, ...d.behavioral_criteria]
  const unrated = all.filter((r) => !r.rating).length
  const noEvidence = all.filter((r) => val(r) !== null && val(r) <= threshold.value && !(r.evidence || '').trim()).length
  const planIncomplete = d.action_plan.filter((a) => !(a.action || '').trim()).length
  const noTasks = isProjects.value && !d.project_tasks.length
  return [
    ...(noTasks ? [{ ok: false, label: t('Add at least one project and task.'), n: 0, go: () => (tab.value = 'role') }] : []),
    { ok: !unrated && live.value.answered > 0, label: t('Rate every criterion (or mark N/A) to submit.'), n: unrated, go: () => nextUnrated() },
    { ok: !noEvidence, label: t('Add evidence for every rating of 1–2.'), n: noEvidence, go: () => gotoMissingEvidence() },
    { ok: !planIncomplete, label: t('Fill in the action for every action plan row.'), n: planIncomplete, go: () => (tab.value = 'summary') },
  ]
})
const readyToSubmit = computed(() => checks.value.every((c) => c.ok))

// ---------------------------------------------------------------- interactions
function rate(row, v) {
  if (!doc.value.can_edit) return
  row.rating = row.rating === v ? '' : v
  touch()
  const n = val(row)
  if (n !== null && n <= threshold.value) {
    nextTick(() => document.getElementById(`ev-${rowKey(row)}`)?.focus())
  }
}

function scrollToRow(row, section) {
  tab.value = section
  nextTick(() => {
    const el = document.getElementById(`row-${rowKey(row)}`)
    if (el) {
      el.scrollIntoView({ behavior: 'smooth', block: 'center' })
      el.classList.add('ring-2', 'ring-brand/50')
      setTimeout(() => el.classList.remove('ring-2', 'ring-brand/50'), 1400)
    }
  })
}
function nextUnrated() {
  const r = jobRows.value.find((x) => !x.rating)
  if (r) return scrollToRow(r, 'role')
  const b = doc.value.behavioral_criteria.find((x) => !x.rating)
  if (b) return scrollToRow(b, 'behavioral')
}
function gotoMissingEvidence() {
  for (const [sec, rows] of [['role', jobRows.value], ['behavioral', doc.value.behavioral_criteria]]) {
    const r = rows.find((x) => val(x) !== null && val(x) <= threshold.value && !(x.evidence || '').trim())
    if (r) return scrollToRow(r, sec)
  }
}

function addAction() {
  doc.value.action_plan.push({ criterion: '', rating: '', evidence: '', action: '', owner_name: doc.value.evaluator_name, deadline: '', review_date: '', status: 'Open' })
  touch()
}
function removeAction(i) {
  doc.value.action_plan.splice(i, 1)
  touch()
}

async function submit() {
  if (!readyToSubmit.value) return
  if (!(await confirmDialog(t('Submit this evaluation? It will be locked and cannot be edited afterwards.'), { okLabel: t('Submit evaluation') }))) return
  submitting.value = true
  clearTimeout(timer)
  try {
    if (saving) await saving
    doc.value = await call('submit_evaluation', { name: doc.value.name, data: payload() })
    saveState.value = 'saved'
    version = savedVersion
    toast(t('Evaluation submitted'))
    window.scrollTo({ top: 0, behavior: 'smooth' })
  } catch (e) {
    toast(e.message, 'error')
  } finally {
    submitting.value = false
  }
}

async function cancelEval() {
  menu.value = false
  if (!(await confirmDialog(t('Cancel this submitted evaluation?'), { danger: true }))) return
  try {
    doc.value = await call('cancel_evaluation', { name: doc.value.name })
  } catch (e) {
    toast(e.message, 'error')
  }
}
async function deleteDraft() {
  menu.value = false
  if (!(await confirmDialog(t('Delete this draft evaluation?'), { danger: true, okLabel: t('Delete') }))) return
  try {
    await call('delete_evaluation', { name: doc.value.name })
    saveState.value = 'saved'
    router.replace('/evaluation')
  } catch (e) {
    toast(e.message, 'error')
  }
}
async function changeTemplate() {
  if (!(await confirmDialog(t('Change the role template? Ratings for criteria that also exist in the new template are kept.')))) return
  try {
    await save()
    doc.value = templateMode.value === 'basis'
      ? await call('change_basis', { name: doc.value.name, basis: 'Role', template: newTemplate.value })
      : await call('change_template', { name: doc.value.name, template: newTemplate.value })
    templateModal.value = false
    templateMode.value = 'change'
  } catch (e) {
    toast(e.message, 'error')
  }
}
async function switchBasis(basis) {
  if (doc.value.evaluation_basis === basis) return
  if (basis === 'Role' && !doc.value.template) {
    templateMode.value = 'basis'
    templateModal.value = true
    return
  }
  try {
    await save()
    doc.value = await call('change_basis', { name: doc.value.name, basis })
    tab.value = 'role'
  } catch (e) {
    toast(e.message, 'error')
  }
}

const erpOpen = ref(false)
const erp = ref(null)
const erpPick = ref({})
const erpBusy = ref(false)
async function openErp() {
  erpOpen.value = true
  erp.value = null
  erpPick.value = {}
  try {
    erp.value = await call('get_erp_projects', { name: doc.value.name })
  } catch (e) {
    toast(e.message, 'error')
    erpOpen.value = false
  }
}
async function addProjects(list) {
  erpBusy.value = true
  try {
    await save()
    const res = await call('add_projects', { name: doc.value.name, projects: list })
    doc.value = res.evaluation
    version++
    savedVersion = version
    saveState.value = 'saved'
    toast(t('{0} project(s) added', res.added))
    return true
  } catch (e) {
    toast(e.message, 'error')
  } finally {
    erpBusy.value = false
  }
}
async function addErpSelected() {
  const list = (erp.value?.projects || []).filter((p) => erpPick.value[p.project]).map((p) => ({ label: p.label, erp_project: p.project }))
  if (list.length && (await addProjects(list))) erpOpen.value = false
}
const fmtMoney = (v) => Math.round(v || 0).toLocaleString('en-US')

function print() {
  menu.value = false
  window.open(`/printview?doctype=Employee%20Evaluation&name=${encodeURIComponent(doc.value.name)}&format=Employee%20Evaluation%20Report&no_letterhead=1&trigger_print=1`, '_blank')
}

const sections = computed(() => [
  { key: 'role', label: isProjects.value ? t('Projects') : t('Role criteria'), rows: jobRows.value, weight: live.value.rw, score: live.value.role },
  { key: 'behavioral', label: t('General factors / behavioral'), rows: doc.value.behavioral_criteria, weight: live.value.bw, score: live.value.beh },
])
const current = computed(() => sections.value.find((s) => s.key === tab.value))
const roleTemplates = computed(() => (store.boot.templates || []).filter((x) => x.template_type === 'Role'))
const statusChip = computed(() => {
  const d = doc.value
  if (d.docstatus === 2) return ['Cancelled', 'bg-[var(--l1)]/10 text-[var(--l1)]']
  if (d.docstatus === 1) return ['Submitted', 'bg-[var(--l4)]/10 text-[var(--l4)]']
  return ['Draft', 'bg-brand/10 text-brand']
})
const strengthPoints = computed(() => (store.boot.feedback_points || []).filter((p) => p.point_type === 'Strength'))
const improvementPoints = computed(() => (store.boot.feedback_points || []).filter((p) => p.point_type === 'Improvement'))
const BTN = ['N/A', '1', '2', '3', '4', '5']
const btnClass = (v) => (v === 'N/A' ? 'lvl-na' : `lvl-${v}`)
</script>

<template>
  <StateBlock v-if="error" :error="error" @retry="load" />
  <div v-else-if="!doc" class="space-y-4 pt-2"><div class="skeleton h-28 rounded-panel" /><div class="skeleton h-[480px] rounded-panel" /></div>
  <div v-else>
    <!-- header -->
    <header class="card mb-4 flex flex-wrap items-center gap-4 p-4 sm:p-5">
      <button class="icon-btn" @click="router.back()"><ArrowRight v-if="lang === 'ar'" class="h-5 w-5" /><ArrowLeft v-else class="h-5 w-5" /></button>
      <Avatar :name="doc.employee.employee_name" :image="doc.employee.image" size="lg" class="hidden sm:grid" />
      <div class="min-w-0 flex-1 basis-[60%]">
        <div class="flex flex-wrap items-center gap-2">
          <h1 class="text-lg font-bold sm:truncate sm:text-xl">{{ doc.employee.employee_name }}</h1>
          <span class="chip" :class="statusChip[1]"><Lock v-if="doc.docstatus" class="h-3 w-3" />{{ t(statusChip[0]) }}</span>
        </div>
        <div class="mt-0.5 flex flex-wrap gap-x-4 gap-y-1 text-xs text-muted">
          <span>{{ doc.employee.designation || t('No designation') }}</span>
          <span class="tnum">{{ t('Period') }}: {{ fmtDate(doc.from_date) }} – {{ fmtDate(doc.to_date) }}</span>
          <span>{{ t('Evaluator') }}: {{ doc.evaluator_name }}</span>
          <router-link v-if="doc.evaluation_cycle" :to="`/evaluation/cycles/${doc.evaluation_cycle}`" class="text-brand">{{ t('Cycle') }}: {{ doc.cycle_name }}</router-link>
        </div>
      </div>
      <div class="flex w-full items-center justify-end gap-2 sm:w-auto">
        <span v-if="doc.can_edit" class="me-auto flex items-center gap-1.5 text-xs text-muted sm:me-0">
          <Loader2 v-if="saveState === 'saving'" class="h-4 w-4 animate-spin" />
          <CloudUpload v-else-if="saveState !== 'saved'" class="h-4 w-4 text-[var(--l2)]" />
          <CloudCheck v-else class="h-4 w-4 text-[var(--l4)]" />
          <span class="hidden sm:inline">{{ saveState === 'saving' ? t('Saving') : saveState === 'saved' ? t('All changes saved') : t('Unsaved changes') }}</span>
        </span>
        <button class="btn btn-sm" @click="print"><Printer class="h-4 w-4" />{{ t('Print') }}</button>
        <div class="relative">
          <button class="icon-btn" @click="menu = !menu"><MoreHorizontal class="h-5 w-5" /></button>
          <div v-if="menu" class="menu end-0" @click.stop>
            <button v-if="doc.can_edit && !isProjects" class="menu-item" @click="(menu = false), (templateMode = 'change'), (templateModal = true)"><Replace class="h-4 w-4" />{{ t('Change template') }}</button>
            <button v-if="doc.can_delete" class="menu-item text-[var(--l1)]" @click="deleteDraft"><Trash2 class="h-4 w-4" />{{ t('Delete draft') }}</button>
            <button v-if="doc.can_cancel" class="menu-item text-[var(--l1)]" @click="cancelEval"><Ban class="h-4 w-4" />{{ t('Cancel evaluation') }}</button>
            <a :href="`/app/employee-evaluation/${doc.name}`" class="menu-item"><Info class="h-4 w-4" />ERPNext · {{ doc.name }}</a>
          </div>
          <div v-if="menu" class="fixed inset-0 z-20" @click="menu = false" />
        </div>
      </div>
    </header>

    <div class="grid items-start gap-4 lg:grid-cols-[minmax(0,1fr)_320px]">
      <!-- main -->
      <div class="min-w-0">
        <div class="mb-3 flex flex-wrap items-center gap-2">
          <div class="seg">
            <button v-for="s in sections" :key="s.key" :class="{ on: tab === s.key }" @click="tab = s.key">
              {{ s.label }}
              <span class="tnum ms-1 opacity-70">{{ s.rows.filter((r) => r.rating).length }}/{{ s.rows.length }}</span>
            </button>
            <button :class="{ on: tab === 'summary' }" @click="tab = 'summary'">
              {{ t('Summary') }} · {{ t('Action plan') }}
              <span v-if="doc.action_plan.length" class="ms-1 rounded-full bg-[var(--l2)] px-1.5 text-[10px] text-white">{{ doc.action_plan.length }}</span>
            </button>
          </div>
          <button class="ms-auto flex items-center gap-1 text-xs font-medium text-brand" @click="showScale = !showScale">
            <Info class="h-3.5 w-3.5" />{{ t('Rating scale') }}<ChevronDown class="h-3.5 w-3.5 transition" :class="{ 'rotate-180': showScale }" />
          </button>
        </div>

        <div v-if="showScale" class="card mb-3 grid gap-2 p-4 sm:grid-cols-5">
          <div v-for="n in [5, 4, 3, 2, 1]" :key="n" :class="`lvl-${n}`" class="rounded-2xl p-3" style="background: color-mix(in srgb, var(--lc) 10%, transparent)">
            <div class="flex items-center gap-2">
              <span class="grid h-6 w-6 place-items-center rounded-lg text-xs font-bold text-white" style="background: var(--lc)">{{ n }}</span>
              <span class="text-sm font-semibold" style="color: var(--lc)">{{ t(SCALE[n][0]) }}</span>
            </div>
            <p class="mt-1 text-xs text-muted">{{ t(SCALE[n][1]) }}</p>
          </div>
        </div>

        <!-- criteria -->
        <template v-if="tab !== 'summary'">
          <div v-if="tab === 'role' && doc.can_edit" class="card mb-3 flex flex-wrap items-center gap-3 p-3">
            <span class="text-xs font-medium text-muted">{{ t('Evaluate by') }}:</span>
            <div class="seg">
              <button :class="{ on: !isProjects }" @click="switchBasis('Role')">{{ t('By role') }}</button>
              <button :class="{ on: isProjects }" @click="switchBasis('Projects')">{{ t('By projects') }}</button>
            </div>
            <button v-if="isProjects" class="btn btn-sm ms-auto" @click="openErp"><Download class="h-4 w-4" />{{ t('Add from ERPNext') }}</button>
          </div>
          <ProjectsBoard v-if="tab === 'role' && isProjects" :tasks="doc.project_tasks" :can-edit="doc.can_edit" :threshold="threshold" @touch="touch" @add-project="(p) => addProjects([{ label: p }])" />
          <p v-if="tab === 'role' && !isProjects && doc.template_focus" class="mb-3 rounded-2xl bg-brand/5 px-4 py-3 text-xs leading-relaxed text-ink2" dir="auto">
            <b>{{ doc.template }}</b> — {{ doc.template_focus }}
          </p>
          <div v-if="!(tab === 'role' && isProjects)" class="space-y-3">
            <article
              v-for="(r, i) in current.rows" :key="r.name" :id="`row-${rowKey(r)}`"
              class="card p-4 transition sm:p-5"
              :class="r.rating ? '' : 'ring-1 ring-inset ring-line'"
            >
              <div class="flex flex-col gap-4 sm:flex-row sm:items-start">
                <div class="flex min-w-0 flex-1 gap-3">
                  <span class="mt-0.5 grid h-7 w-7 shrink-0 place-items-center rounded-full text-xs font-bold"
                    :class="r.rating ? btnClass(r.rating) + ' text-white' : 'bg-field text-muted'"
                    :style="r.rating ? 'background: var(--lc)' : ''">{{ i + 1 }}</span>
                  <div class="min-w-0" dir="ltr">
                    <h3 class="text-start font-semibold leading-snug">{{ r.criterion }}</h3>
                    <p class="mt-1 text-start text-xs leading-relaxed text-muted">{{ r.description }}</p>
                  </div>
                </div>
                <div class="ltr flex shrink-0 overflow-hidden rounded-2xl border border-line" role="radiogroup" :aria-label="r.criterion">
                  <button
                    v-for="v in BTN" :key="v" type="button" role="radio" :aria-checked="r.rating === v"
                    :disabled="!doc.can_edit" :title="v === 'N/A' ? t('No evidence for this period') : t(SCALE[v][0])"
                    class="h-10 border-s border-line text-sm font-bold transition first:border-s-0"
                    :class="[btnClass(v), v === 'N/A' ? 'w-12 text-[11px]' : 'w-10', r.rating === v ? 'text-white' : doc.can_edit ? 'hover:bg-field' : 'opacity-40']"
                    :style="r.rating === v ? 'background: var(--lc)' : ''"
                    @click="rate(r, v)"
                  >{{ v === 'N/A' ? t('N/A') : v }}</button>
                </div>
              </div>
              <div class="mt-3 sm:ps-10">
                <textarea
                  v-if="doc.can_edit" :id="`ev-${rowKey(r)}`" v-model="r.evidence" @input="touch" rows="1"
                  class="input min-h-[38px] resize-y text-xs"
                  :class="val(r) !== null && val(r) <= threshold && !(r.evidence || '').trim() ? 'border-[var(--l2)] bg-[var(--l2)]/5' : ''"
                  :placeholder="val(r) !== null && val(r) <= threshold ? t('Evidence is required for ratings of 1–2') : t('Add evidence or a comment…')"
                />
                <p v-else-if="r.evidence" class="whitespace-pre-wrap rounded-xl bg-field px-3 py-2 text-xs text-ink2">{{ r.evidence }}</p>
              </div>
            </article>
          </div>
        </template>

        <!-- summary & action plan -->
        <template v-else>
          <div class="card p-5 sm:p-6">
            <div class="grid gap-6 lg:grid-cols-2">
              <div>
                <h3 class="mb-1 flex items-center gap-2 font-bold"><span class="h-2.5 w-2.5 rounded-full bg-[var(--l4)]" />{{ t('Strengths') }}</h3>
                <p v-if="doc.can_edit" class="mb-3 text-xs text-muted">{{ t('Pick what applies, then add your own notes.') }}</p>
                <PointPicker :points="strengthPoints" v-model="doc.strength_points" :disabled="!doc.can_edit" @update:model-value="touch" />
                <textarea v-if="doc.can_edit || doc.strengths" v-model="doc.strengths" @input="touch" :disabled="!doc.can_edit" rows="3" class="input mt-3" :placeholder="t('Other strengths or details…')" />
              </div>
              <div>
                <h3 class="mb-1 flex items-center gap-2 font-bold"><span class="h-2.5 w-2.5 rounded-full bg-[var(--l2)]" />{{ t('Areas for improvement') }}</h3>
                <p v-if="doc.can_edit" class="mb-3 text-xs text-muted">{{ t('Pick what applies, then add your own notes.') }}</p>
                <PointPicker :points="improvementPoints" v-model="doc.improvement_points" :disabled="!doc.can_edit" @update:model-value="touch" />
                <textarea v-if="doc.can_edit || doc.development_areas" v-model="doc.development_areas" @input="touch" :disabled="!doc.can_edit" rows="3" class="input mt-3" :placeholder="t('Other areas or details…')" />
              </div>
            </div>
            <label class="mt-4 block"><span class="label">{{ t("Manager's notes (development plan)") }}</span>
              <textarea v-model="doc.manager_comments" @input="touch" :disabled="!doc.can_edit" rows="4" class="input" /></label>
          </div>

          <div class="card mt-4 p-5 sm:p-6">
            <div class="mb-1 flex items-center justify-between gap-2">
              <h2 class="text-lg font-bold">{{ t('Action plan') }}</h2>
              <button v-if="doc.can_edit" class="btn btn-sm" @click="addAction"><Plus class="h-4 w-4" />{{ t('Add row') }}</button>
            </div>
            <p class="mb-4 text-xs text-muted">{{ t('Low scores (1–2) are added here automatically. Agree a clear action, owner, deadline and review date.') }}</p>
            <div v-if="!doc.action_plan.length" class="rounded-2xl border border-dashed border-line py-8 text-center text-sm text-muted">—</div>
            <div v-for="(a, i) in doc.action_plan" :key="i" class="mb-3 rounded-2xl border border-line p-4">
              <div class="mb-3 flex items-center gap-2">
                <span v-if="a.rating" class="grid h-6 w-6 place-items-center rounded-lg text-xs font-bold text-white" :class="`lvl-${a.rating}`" style="background: var(--lc)">{{ a.rating }}</span>
                <input v-model="a.criterion" @input="touch" :disabled="!doc.can_edit" class="input h-9 flex-1 font-semibold" :placeholder="t('Criterion')" dir="auto" />
                <button v-if="doc.can_edit" class="icon-btn" @click="removeAction(i)"><X class="h-4 w-4" /></button>
              </div>
              <div class="grid gap-3 sm:grid-cols-2">
                <label><span class="label">{{ t('Evidence') }}</span><textarea v-model="a.evidence" @input="touch" :disabled="!doc.can_edit" rows="2" class="input text-xs" /></label>
                <label><span class="label">{{ t('Action / support') }} *</span>
                  <textarea v-model="a.action" @input="touch" :disabled="!doc.can_edit" rows="2" class="input text-xs" :class="!(a.action || '').trim() ? 'border-[var(--l2)]' : ''" /></label>
              </div>
              <div class="mt-3 grid grid-cols-2 gap-3 sm:grid-cols-4">
                <label><span class="label">{{ t('Owner') }}</span><input v-model="a.owner_name" @input="touch" :disabled="!doc.can_edit" class="input h-9 text-xs" /></label>
                <label><span class="label">{{ t('Deadline') }}</span><input type="date" v-model="a.deadline" @input="touch" :disabled="!doc.can_edit" class="input h-9 text-xs" /></label>
                <label><span class="label">{{ t('Review date') }}</span><input type="date" v-model="a.review_date" @input="touch" :disabled="!doc.can_edit" class="input h-9 text-xs" /></label>
                <label><span class="label">{{ t('Status') }}</span>
                  <select v-model="a.status" @change="touch" :disabled="!doc.can_edit" class="input h-9 text-xs">
                    <option value="Open">{{ t('Open') }}</option><option value="In Progress">{{ t('In Progress') }}</option><option value="Done">{{ t('Done') }}</option>
                  </select></label>
              </div>
            </div>
          </div>
        </template>
      </div>

      <!-- side -->
      <aside class="space-y-4 lg:sticky lg:top-4">
        <div class="card p-5 text-center">
          <div class="flex justify-center"><ScoreRing :score="live.overall" /></div>
          <div class="mt-2 font-bold" :class="live.level ? `lvl-${live.level.n}` : ''" :style="live.level ? 'color: var(--lc)' : ''">
            {{ live.level ? t(live.level.key) : t('Not rated yet') }}
          </div>
          <dl class="mt-4 space-y-2 text-sm">
            <div class="flex justify-between"><dt class="text-muted">{{ t('Role criteria') }} <span class="text-xs">({{ live.rw }}%)</span></dt><dd class="tnum font-semibold">{{ fmtScore(live.role) }}</dd></div>
            <div class="flex justify-between"><dt class="text-muted">{{ t('Behavioral') }} <span class="text-xs">({{ live.bw }}%)</span></dt><dd class="tnum font-semibold">{{ fmtScore(live.beh) }}</dd></div>
            <div class="flex justify-between"><dt class="text-muted">{{ t('Percentage') }}</dt><dd class="tnum font-semibold">{{ live.overall ? ((live.overall / 5) * 100).toFixed(1) + '%' : '–' }}</dd></div>
          </dl>
          <div class="mt-4 h-2 overflow-hidden rounded-full bg-field">
            <div class="h-full rounded-full bg-brand transition-all" :style="{ width: (live.total ? (live.answered / live.total) * 100 : 0) + '%' }" />
          </div>
          <div class="tnum mt-1.5 text-xs text-muted">{{ t('{0} of {1} rated', live.answered, live.total) }}</div>
          <button v-if="doc.can_edit && live.answered < live.total" class="btn btn-sm mt-3 w-full" @click="nextUnrated">
            <SkipForward class="h-4 w-4" />{{ t('Next unrated') }}
          </button>
        </div>

        <div v-if="doc.can_edit" class="card p-5">
          <ul class="space-y-2.5">
            <li v-for="(c, i) in checks" :key="i">
              <button class="flex w-full items-start gap-2 text-start text-xs" :class="c.ok ? 'text-muted' : 'text-ink'" @click="!c.ok && c.go()">
                <CheckCircle2 v-if="c.ok" class="mt-0.5 h-4 w-4 shrink-0 text-[var(--l4)]" />
                <Circle v-else class="mt-0.5 h-4 w-4 shrink-0 text-[var(--l2)]" />
                <span>{{ c.label }} <b v-if="!c.ok && c.n" class="tnum text-[var(--l2)]">({{ c.n }})</b></span>
              </button>
            </li>
          </ul>
          <button class="btn btn-primary mt-4 w-full" :disabled="!readyToSubmit || submitting" @click="submit">
            <Loader2 v-if="submitting" class="h-4 w-4 animate-spin" /><CheckCircle2 v-else class="h-4 w-4" />{{ t('Submit evaluation') }}
          </button>
        </div>

        <div v-if="doc.history.length" class="card p-5">
          <h3 class="mb-3 text-sm font-bold">{{ t('Previous evaluations') }}</h3>
          <router-link v-for="h in doc.history" :key="h.name" :to="`/evaluation/e/${h.name}`" class="flex items-center justify-between gap-2 rounded-xl px-2 py-2 text-xs hover:bg-hover">
            <span class="tnum text-muted">{{ fmtDate(h.from_date) }} – {{ fmtDate(h.to_date) }}</span>
            <span class="flex items-center gap-2"><LevelChip :level="h.performance_level" /><b class="tnum">{{ fmtScore(h.overall_score) }}</b></span>
          </router-link>
        </div>
      </aside>
    </div>

    <Modal v-if="erpOpen" :title="t('Add from ERPNext')" wide @close="erpOpen = false">
      <div v-if="!erp" class="space-y-2 py-2"><div v-for="i in 4" :key="i" class="skeleton h-12" /></div>
      <template v-else>
        <p class="mb-3 text-xs text-muted">
          {{ t('Projects from submitted sales invoices between {0} and {1} where this employee is in the sales team.', fmtDate(doc.from_date), fmtDate(doc.to_date)) }}
          <span v-if="erp.sales_persons.length"> · {{ t('Sales person') }}: <b>{{ erp.sales_persons.join('، ') }}</b></span>
        </p>
        <div v-if="!erp.sales_persons.length" class="rounded-2xl bg-field p-6 text-center text-sm text-muted">{{ t('This employee is not linked to a Sales Person in ERPNext.') }}</div>
        <div v-else-if="!erp.projects.length" class="rounded-2xl bg-field p-6 text-center text-sm text-muted">{{ t('No invoiced projects for this employee in the evaluation period.') }}</div>
        <div v-else class="divide-y divide-line overflow-hidden rounded-2xl border border-line">
          <label v-for="p in erp.projects" :key="p.project" class="flex cursor-pointer items-center gap-3 p-3" :class="p.already_added ? 'cursor-default opacity-50' : 'hover:bg-hover'">
            <input type="checkbox" class="h-4 w-4 shrink-0 accent-[#4f3ff0]" v-model="erpPick[p.project]" :disabled="p.already_added" />
            <span class="min-w-0 flex-1">
              <span class="block truncate text-sm font-semibold" dir="auto">{{ p.label }}</span>
              <span class="block truncate text-xs text-muted" dir="auto">{{ p.customer_name || p.customer }} · {{ t('{0} invoices', p.invoices) }} · {{ fmtDate(p.first_invoice) }}<span v-if="p.last_invoice !== p.first_invoice"> – {{ fmtDate(p.last_invoice) }}</span></span>
            </span>
            <span class="shrink-0 text-end">
              <span class="tnum block text-sm font-bold">{{ fmtMoney(p.net_total) }}</span>
              <span class="tnum block text-[11px] text-muted">{{ t('Share') }} {{ Math.round(p.share || 0) }}%</span>
            </span>
            <span v-if="p.already_added" class="chip bg-[var(--l4)]/10 text-[var(--l4)]">{{ t('Added') }}</span>
          </label>
        </div>
      </template>
      <template #footer>
        <button class="btn" @click="erpOpen = false">{{ t('Cancel') }}</button>
        <button class="btn btn-primary" :disabled="erpBusy || !Object.values(erpPick).some(Boolean)" @click="addErpSelected">
          <Loader2 v-if="erpBusy" class="h-4 w-4 animate-spin" />{{ t('Add {0} project(s)', Object.values(erpPick).filter(Boolean).length) }}
        </button>
      </template>
    </Modal>

    <Modal v-if="templateModal" :title="t('Change template')" @close="templateModal = false">
      <label><span class="label">{{ t('Role template') }}</span>
        <select v-model="newTemplate" class="input">
          <option v-for="tp in roleTemplates" :key="tp.name" :value="tp.name">{{ tp.name }}</option>
        </select></label>
      <template #footer>
        <button class="btn" @click="templateModal = false">{{ t('Cancel') }}</button>
        <button class="btn btn-primary" :disabled="!newTemplate || (templateMode === 'change' && newTemplate === doc.template)" @click="changeTemplate">{{ t('Save') }}</button>
      </template>
    </Modal>
  </div>
</template>
