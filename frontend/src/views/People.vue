<script setup>
import { ref, computed, onMounted } from 'vue'
import { onBeforeRouteLeave } from 'vue-router'
import { Search, Upload, Save, Loader2, AlertTriangle, Table2, ListTree, Plus, Undo2 } from 'lucide-vue-next'
import { call } from '../api'
import { store, toast, confirmDialog } from '../store'
import { t } from '../i18n'
import Avatar from '../components/Avatar.vue'
import StateBlock from '../components/StateBlock.vue'
import Modal from '../components/Modal.vue'

const M = (m) => `pr_evaluation.people.${m}`
const data = ref(null)
const rows = ref([])
const original = ref({})
const error = ref(null)
const q = ref('')
const dept = ref('')
const view = ref('table')
const saving = ref(false)

const FIELDS = ['job_title', 'template', 'evaluation_department', 'evaluation_manager', 'include_in_evaluation']
const snap = (r) => JSON.stringify(FIELDS.map((f) => r[f] ?? null))

function adopt(res) {
  data.value = res
  rows.value = res.rows.map((r) => ({ ...r }))
  original.value = Object.fromEntries(rows.value.map((r) => [r.employee, snap(r)]))
}
async function load() {
  error.value = null
  try {
    adopt(await call(M('get_people')))
  } catch (e) {
    error.value = e.message
  }
}
onMounted(load)

const changed = computed(() => rows.value.filter((r) => original.value[r.employee] !== snap(r)))
const byId = computed(() => Object.fromEntries(rows.value.map((r) => [r.employee, r])))
// what the evaluation app will actually use: the profile if set up, else ERPNext
const effManager = (r) => (r.has_profile || r._seeded ? r.evaluation_manager : r.erp_manager)
const effTitle = (r) => r.job_title || r.erp_designation
const effTemplate = (r) => r.template || r.erp_template

const shown = computed(() =>
  rows.value.filter((r) => {
    if (dept.value === '__none') { if (r.evaluation_department) return false }
    else if (dept.value && r.evaluation_department !== dept.value) return false
    if (!q.value) return true
    const s = q.value.toLowerCase()
    return [r.employee_name, r.employee, r.job_title, r.erp_designation].some((x) => (x || '').toLowerCase().includes(s))
  }),
)
const stats = computed(() => ({
  total: rows.value.length,
  configured: rows.value.filter((r) => r.has_profile).length,
  noTemplate: rows.value.filter((r) => r.include_in_evaluation && !effTemplate(r)).length,
}))

function touchRow(r) {
  // editing a row turns it into an evaluation profile; keep ERPNext's manager unless changed
  if (!r.has_profile && !r._seeded) {
    r._seeded = true
    if (r.evaluation_manager == null) r.evaluation_manager = r.erp_manager
  }
}
function setManager(r, v) {
  r._seeded = true
  r.evaluation_manager = v || null
}
function undo() {
  adopt(data.value)
}
async function save() {
  saving.value = true
  try {
    adopt(await call(M('save_people'), { rows: changed.value }))
    store.boot = await call('boot')
    toast(t('Saved'))
  } catch (e) {
    toast(e.message, 'error')
  } finally {
    saving.value = false
  }
}
onBeforeRouteLeave(async () => {
  if (changed.value.length) return await confirmDialog(t('You have unsaved changes. Leave without saving?'), { danger: true, okLabel: t('Leave') })
})

// ------------------------------------------------------------ departments
const deptModal = ref(false)
const newDept = ref({ name: '', ar: '' })
async function addDept() {
  try {
    data.value.departments = await call(M('add_department'), { department_name: newDept.value.name, department_name_ar: newDept.value.ar })
    deptModal.value = false
    newDept.value = { name: '', ar: '' }
  } catch (e) {
    toast(e.message, 'error')
  }
}

// ------------------------------------------------------------ tree view
const tree = computed(() => {
  const kids = {}
  const roots = []
  for (const r of rows.value) {
    if (!r.include_in_evaluation) continue
    const m = effManager(r)
    if (m && byId.value[m]?.include_in_evaluation) (kids[m] ||= []).push(r)
    else roots.push(r)
  }
  const flat = []
  const walk = (r, depth, seen) => {
    if (seen.has(r.employee)) return
    seen.add(r.employee)
    flat.push({ r, depth, n: (kids[r.employee] || []).length })
    for (const c of (kids[r.employee] || []).sort((a, b) => a.employee_name.localeCompare(b.employee_name))) walk(c, depth + 1, seen)
  }
  const seen = new Set()
  roots.sort((a, b) => (kids[b.employee]?.length || 0) - (kids[a.employee]?.length || 0)).forEach((r) => walk(r, 0, seen))
  return flat
})

// ------------------------------------------------------------ import
const importOpen = ref(false)
const preview = ref(null)
const importing = ref(false)
const fileInput = ref(null)
const WARN = {
  employee_not_found: 'Employee not found in ERPNext',
  employee_not_active: 'Employee is not active',
  no_template: 'No matching role template',
  manager_not_found: 'Manager not found',
  manager_not_active: 'Manager is not active',
}
function pickFile() {
  fileInput.value.value = ''
  fileInput.value.click()
}
function onFile(e) {
  const f = e.target.files[0]
  if (!f) return
  const reader = new FileReader()
  reader.onload = async () => {
    importing.value = true
    try {
      const res = await call(M('import_preview'), { content: reader.result, filename: f.name })
      res.rows.forEach((r) => (r.apply = !!r.employee && r.status === 'Active'))
      preview.value = res
      importOpen.value = true
    } catch (err) {
      toast(err.message, 'error')
    } finally {
      importing.value = false
    }
  }
  reader.readAsDataURL(f)
}
async function applyImport() {
  importing.value = true
  try {
    const res = await call(M('import_apply'), { rows: preview.value.rows.filter((r) => r.apply) })
    importOpen.value = false
    await load()
    store.boot = await call('boot')
    toast(t('{0} employees updated', res.imported))
  } catch (e) {
    toast(e.message, 'error')
  } finally {
    importing.value = false
  }
}
const deptLabel = (d) => d.name + (d.department_name_ar ? ` · ${d.department_name_ar}` : '')
</script>

<template>
  <StateBlock v-if="error" :error="error" @retry="load" />
  <div v-else-if="!data" class="space-y-4"><div class="skeleton h-20 rounded-panel" /><div class="skeleton h-[480px] rounded-panel" /></div>
  <div v-else>
    <div class="mb-4 flex flex-wrap items-center gap-3">
      <div>
        <h1 class="text-2xl font-bold">{{ t('Employees & Roles') }}</h1>
        <p class="mt-0.5 text-xs text-muted">{{ t('Job titles, departments and managers used for evaluations only — ERPNext records are not changed.') }}</p>
      </div>
      <div class="ms-auto flex flex-wrap items-center gap-2">
        <input ref="fileInput" type="file" accept=".xlsx" class="hidden" @change="onFile" />
        <button class="btn" :disabled="importing" @click="pickFile"><Loader2 v-if="importing" class="h-4 w-4 animate-spin" /><Upload v-else class="h-4 w-4" />{{ t('Import from Excel') }}</button>
        <button class="btn" @click="deptModal = true"><Plus class="h-4 w-4" />{{ t('New department') }}</button>
      </div>
    </div>

    <div class="mb-4 grid grid-cols-3 gap-3">
      <div class="card p-4"><div class="tnum text-xl font-bold">{{ stats.total }}</div><div class="text-xs text-muted">{{ t('Active employees') }}</div></div>
      <div class="card p-4"><div class="tnum text-xl font-bold">{{ stats.configured }}</div><div class="text-xs text-muted">{{ t('With evaluation profile') }}</div></div>
      <div class="card p-4"><div class="tnum text-xl font-bold" :class="stats.noTemplate ? 'text-[var(--l2)]' : ''">{{ stats.noTemplate }}</div><div class="text-xs text-muted">{{ t('Without role template') }}</div></div>
    </div>

    <div class="mb-3 flex flex-wrap items-center gap-2">
      <div class="relative"><Search class="pointer-events-none absolute start-3 top-3 h-4 w-4 text-muted" /><input v-model="q" class="input w-60 bg-panel ps-9" :placeholder="t('Search employee…')" /></div>
      <select v-model="dept" class="input w-auto bg-panel">
        <option value="">{{ t('Department') }}: {{ t('All') }}</option>
        <option value="__none">{{ t('No department') }}</option>
        <option v-for="d in data.departments" :key="d.name" :value="d.name">{{ deptLabel(d) }}</option>
      </select>
      <div class="seg ms-auto bg-panel">
        <button :class="{ on: view === 'table' }" @click="view = 'table'"><Table2 class="inline h-3.5 w-3.5" /> {{ t('Table') }}</button>
        <button :class="{ on: view === 'tree' }" @click="view = 'tree'"><ListTree class="inline h-3.5 w-3.5" /> {{ t('Structure') }}</button>
      </div>
    </div>

    <!-- table -->
    <div v-if="view === 'table'" class="card overflow-hidden">
      <div class="overflow-x-auto">
        <table class="w-full">
          <thead class="border-b border-line">
            <tr>
              <th>{{ t('Employee') }}</th><th>{{ t('Job title') }}</th><th>{{ t('Role template') }}</th>
              <th>{{ t('Department') }}</th><th>{{ t('Direct manager') }}</th><th class="text-center">{{ t('Evaluate') }}</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-line">
            <tr v-for="r in shown" :key="r.employee" :class="[original[r.employee] !== snap(r) ? 'bg-brand/5' : '', r.include_in_evaluation ? '' : 'opacity-50']">
              <td class="min-w-[210px]">
                <div class="flex items-center gap-3">
                  <Avatar :name="r.employee_name" :image="r.image" size="sm" />
                  <div class="min-w-0">
                    <div class="truncate font-semibold">{{ r.employee_name }}</div>
                    <div class="truncate text-[11px] text-muted">{{ r.employee }}<span v-if="!r.has_profile"> · {{ t('from ERPNext') }}</span></div>
                  </div>
                </div>
              </td>
              <td class="min-w-[180px]"><input v-model="r.job_title" @input="touchRow(r)" class="input h-9 text-xs" :placeholder="r.erp_designation || '—'" /></td>
              <td class="min-w-[200px]">
                <select v-model="r.template" @change="touchRow(r)" class="input h-9 text-xs" :class="r.include_in_evaluation && !effTemplate(r) ? 'border-[var(--l2)]' : ''">
                  <option :value="null">{{ r.erp_template ? `${r.erp_template} (${t('from ERPNext')})` : '—' }}</option>
                  <option v-for="tp in data.templates" :key="tp" :value="tp">{{ tp }}</option>
                </select>
              </td>
              <td class="min-w-[160px]">
                <select v-model="r.evaluation_department" @change="touchRow(r)" class="input h-9 text-xs">
                  <option :value="null">—</option>
                  <option v-for="d in data.departments" :key="d.name" :value="d.name">{{ deptLabel(d) }}</option>
                </select>
              </td>
              <td class="min-w-[190px]">
                <select :value="effManager(r)" @change="setManager(r, $event.target.value)" class="input h-9 text-xs">
                  <option :value="null">—</option>
                  <option v-for="m in rows.filter((x) => x.employee !== r.employee)" :key="m.employee" :value="m.employee">{{ m.employee_name }}</option>
                </select>
              </td>
              <td class="text-center">
                <input type="checkbox" v-model="r.include_in_evaluation" :true-value="1" :false-value="0" @change="touchRow(r)" class="h-4 w-4 accent-[#4f3ff0]" />
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- tree -->
    <div v-else class="card p-4 sm:p-6">
      <div v-for="n in tree" :key="n.r.employee" class="flex items-center gap-3 py-1.5" :style="{ paddingInlineStart: n.depth * 28 + 'px' }">
        <span v-if="n.depth" class="h-px w-4 bg-line" />
        <Avatar :name="n.r.employee_name" :image="n.r.image" size="sm" />
        <div class="min-w-0">
          <div class="truncate text-sm font-semibold">{{ n.r.employee_name }} <span v-if="n.n" class="chip bg-brand/10 text-brand">{{ n.n }}</span></div>
          <div class="truncate text-xs text-muted">{{ effTitle(n.r) || '—' }}<span v-if="n.r.evaluation_department"> · {{ n.r.evaluation_department }}</span></div>
        </div>
        <span v-if="effTemplate(n.r)" class="chip bg-field text-muted">{{ effTemplate(n.r) }}</span>
        <span v-else class="chip text-[var(--l2)]"><AlertTriangle class="h-3 w-3" />{{ t('No role template') }}</span>
      </div>
    </div>

    <!-- save bar -->
    <transition name="fade">
      <div v-if="changed.length" class="fixed inset-x-0 bottom-20 z-30 flex justify-center px-4 md:bottom-6">
        <div class="flex items-center gap-3 rounded-full bg-[#1f1c2e] py-2 pe-2 ps-5 text-sm text-white shadow-2xl dark:bg-white dark:text-[#1f1c2e]">
          <span>{{ t('{0} unsaved changes', changed.length) }}</span>
          <button class="btn btn-sm bg-transparent text-inherit shadow-none ring-0 hover:bg-white/10" @click="undo"><Undo2 class="h-4 w-4" />{{ t('Undo') }}</button>
          <button class="btn btn-primary btn-sm" :disabled="saving" @click="save"><Loader2 v-if="saving" class="h-4 w-4 animate-spin" /><Save v-else class="h-4 w-4" />{{ t('Save') }}</button>
        </div>
      </div>
    </transition>

    <Modal v-if="deptModal" :title="t('New department')" @close="deptModal = false">
      <label class="block"><span class="label">{{ t('Department name') }}</span><input v-model="newDept.name" class="input" dir="ltr" /></label>
      <label class="mt-3 block"><span class="label">{{ t('Arabic name') }}</span><input v-model="newDept.ar" class="input" /></label>
      <template #footer>
        <button class="btn" @click="deptModal = false">{{ t('Cancel') }}</button>
        <button class="btn btn-primary" :disabled="!newDept.name.trim()" @click="addDept">{{ t('Add') }}</button>
      </template>
    </Modal>

    <Modal v-if="importOpen" :title="t('Import from Excel')" wide @close="importOpen = false">
      <p class="mb-3 text-xs text-muted">{{ t('Review the matches below. Only checked rows will be saved.') }}</p>
      <div class="overflow-x-auto rounded-2xl border border-line">
        <table class="w-full">
          <thead class="border-b border-line"><tr><th /><th>{{ t('In the file') }}</th><th>{{ t('Employee') }}</th><th>{{ t('Role template') }}</th><th>{{ t('Department') }}</th><th>{{ t('Direct manager') }}</th></tr></thead>
          <tbody class="divide-y divide-line">
            <tr v-for="(r, i) in preview.rows" :key="i" :class="r.apply ? '' : 'opacity-50'">
              <td><input type="checkbox" v-model="r.apply" :disabled="!r.employee" class="h-4 w-4 accent-[#4f3ff0]" /></td>
              <td class="text-xs"><div class="font-semibold">{{ r.file.name }}</div><div class="text-muted">{{ r.file.number }} · {{ r.file.title }}</div></td>
              <td class="text-xs">
                <span v-if="r.employee">{{ r.employee_name }}<span class="block text-muted">{{ r.employee }}</span></span>
                <span v-for="w in r.warnings" :key="w" class="mt-1 flex items-center gap-1 text-[var(--l2)]"><AlertTriangle class="h-3 w-3 shrink-0" />{{ t(WARN[w]) }}</span>
              </td>
              <td class="min-w-[190px]">
                <select v-model="r.template" class="input h-8 text-xs" :class="!r.template ? 'border-[var(--l2)]' : ''">
                  <option :value="null">—</option>
                  <option v-for="tp in preview.templates" :key="tp" :value="tp">{{ tp }}</option>
                </select>
              </td>
              <td class="whitespace-nowrap text-xs">{{ r.evaluation_department }} <span v-if="r.new_department" class="chip bg-[var(--l4)]/10 text-[var(--l4)]">{{ t('new') }}</span></td>
              <td class="whitespace-nowrap text-xs">{{ r.manager_name || '—' }}</td>
            </tr>
          </tbody>
        </table>
      </div>
      <template #footer>
        <button class="btn" @click="importOpen = false">{{ t('Cancel') }}</button>
        <button class="btn btn-primary" :disabled="importing || !preview.rows.some((r) => r.apply)" @click="applyImport">
          <Loader2 v-if="importing" class="h-4 w-4 animate-spin" />{{ t('Apply {0} rows', preview.rows.filter((r) => r.apply).length) }}
        </button>
      </template>
    </Modal>
  </div>
</template>
