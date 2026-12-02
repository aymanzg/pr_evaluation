<script setup>
import { ref, computed, nextTick } from 'vue'
import { Plus, X, FolderKanban, CalendarCheck } from 'lucide-vue-next'
import { t, fmtDate, fmtScore, SCALE } from '../i18n'
import { rowKey } from '../rowkey'

const props = defineProps({
  tasks: { type: Array, required: true },
  canEdit: Boolean,
  threshold: { type: Number, default: 2 },
})
const emit = defineEmits(['touch', 'add-project'])

const BTN = ['N/A', '1', '2', '3', '4', '5']
const btnClass = (v) => (v === 'N/A' ? 'lvl-na' : `lvl-${v}`)
const val = (r) => (/^[1-5]$/.test(r.rating || '') ? Number(r.rating) : null)

const groups = computed(() => {
  const map = new Map()
  for (const task of props.tasks) {
    if (!map.has(task.project)) map.set(task.project, [])
    map.get(task.project).push(task)
  }
  return [...map.entries()].map(([project, tasks]) => {
    const rated = tasks.filter((x) => val(x) !== null)
    const tw = rated.reduce((a, x) => a + (Number(x.weight) || 1), 0)
    const avg = tw ? rated.reduce((a, x) => a + val(x) * (Number(x.weight) || 1), 0) / tw : 0
    return { project, tasks, avg, done: tasks.filter((x) => x.rating).length }
  })
})

function rate(task, v) {
  if (!props.canEdit) return
  task.rating = task.rating === v ? '' : v
  emit('touch')
  const n = val(task)
  if (n !== null && n <= props.threshold) nextTick(() => document.getElementById(`ev-${rowKey(task)}`)?.focus())
}

const newTask = ref({})
function addTask(project) {
  const name = (newTask.value[project] || '').trim()
  if (!name) return
  props.tasks.push({ project, task: name, rating: '', weight: 1, evidence: '' })
  newTask.value[project] = ''
  emit('touch')
}
function removeTask(task) {
  const i = props.tasks.indexOf(task)
  if (i >= 0) props.tasks.splice(i, 1)
  emit('touch')
}
const newProject = ref('')
function addProject() {
  const p = newProject.value.trim()
  if (!p) return
  emit('add-project', p)
  newProject.value = ''
}
</script>

<template>
  <div class="space-y-4">
    <div v-if="!tasks.length" class="card flex flex-col items-center px-6 py-10 text-center">
      <div class="mb-3 grid h-12 w-12 place-items-center rounded-2xl bg-brand/10 text-brand"><FolderKanban class="h-6 w-6" /></div>
      <p class="text-sm font-semibold">{{ t('No projects yet') }}</p>
      <p class="mt-1 max-w-sm text-xs text-muted">{{ t('Add the projects this employee worked on — from ERPNext (by sales person) or manually. Each project gets the standard project criteria.') }}</p>
    </div>

    <section v-for="g in groups" :key="g.project" class="card p-4 sm:p-5">
      <div class="mb-3 flex items-center gap-3">
        <div class="grid h-9 w-9 shrink-0 place-items-center rounded-xl bg-brand/10 text-brand"><FolderKanban class="h-4 w-4" /></div>
        <div class="min-w-0 flex-1">
          <h3 class="truncate font-bold" dir="auto">{{ g.project }}</h3>
          <p class="tnum text-xs text-muted">{{ t('{0} of {1} rated', g.done, g.tasks.length) }}</p>
        </div>
        <span class="tnum text-lg font-bold">{{ fmtScore(g.avg) }}</span>
      </div>

      <div class="divide-y divide-line rounded-2xl border border-line">
        <div v-for="task in g.tasks" :key="rowKey(task)" :id="`row-${rowKey(task)}`" class="p-3 transition">
          <div class="flex flex-col gap-3 sm:flex-row sm:items-center">
            <div class="min-w-0 flex-1">
              <p class="text-sm font-medium leading-snug" dir="auto" :title="task.description || ''">{{ task.task }}</p>
              <p v-if="task.description" class="mt-0.5 line-clamp-2 text-[11px] leading-relaxed text-muted" dir="ltr">{{ task.description }}</p>
              <p v-if="task.completed_on || task.due_date" class="tnum mt-0.5 flex items-center gap-1 text-[11px] text-muted">
                <CalendarCheck class="h-3 w-3" />{{ task.completed_on ? t('Completed') + ' ' + fmtDate(task.completed_on) : t('Due') + ' ' + fmtDate(task.due_date) }}
              </p>
            </div>
            <div class="ltr flex shrink-0 overflow-hidden rounded-xl border border-line">
              <button
                v-for="v in BTN" :key="v" type="button" :disabled="!canEdit" :title="v === 'N/A' ? t('No evidence for this period') : t(SCALE[v][0])"
                class="h-9 border-s border-line text-xs font-bold transition first:border-s-0"
                :class="[btnClass(v), v === 'N/A' ? 'w-11 text-[10px]' : 'w-9', task.rating === v ? 'text-white' : canEdit ? 'hover:bg-field' : 'opacity-40']"
                :style="task.rating === v ? 'background: var(--lc)' : ''"
                @click="rate(task, v)"
              >{{ v === 'N/A' ? t('N/A') : v }}</button>
            </div>
            <button v-if="canEdit" class="icon-btn h-8 w-8 shrink-0 text-muted" :title="t('Remove')" @click="removeTask(task)"><X class="h-4 w-4" /></button>
          </div>
          <textarea
            v-if="canEdit && (task.rating || task.evidence)" :id="`ev-${rowKey(task)}`" v-model="task.evidence" @input="emit('touch')" rows="1"
            class="input mt-2 min-h-[34px] resize-y text-xs"
            :class="val(task) !== null && val(task) <= threshold && !(task.evidence || '').trim() ? 'border-[var(--l2)] bg-[var(--l2)]/5' : ''"
            :placeholder="val(task) !== null && val(task) <= threshold ? t('Evidence is required for ratings of 1–2') : t('Add evidence or a comment…')"
          />
          <p v-else-if="!canEdit && task.evidence" class="mt-2 whitespace-pre-wrap rounded-xl bg-field px-3 py-2 text-xs text-ink2">{{ task.evidence }}</p>
        </div>
        <div v-if="canEdit" class="flex items-center gap-2 p-2">
          <input v-model="newTask[g.project]" @keydown.enter.prevent="addTask(g.project)" class="input h-9 flex-1 text-xs" :placeholder="t('Add a task to this project…')" dir="auto" />
          <button class="btn btn-sm" :disabled="!(newTask[g.project] || '').trim()" @click="addTask(g.project)"><Plus class="h-4 w-4" /></button>
        </div>
      </div>
    </section>

    <div v-if="canEdit" class="card p-4 sm:p-5">
      <h3 class="mb-3 text-sm font-bold">{{ t('Add project manually') }}</h3>
      <div class="flex gap-2">
        <input v-model="newProject" @keydown.enter.prevent="addProject" class="input h-9 flex-1 text-xs" :placeholder="t('Project name')" dir="auto" />
        <button class="btn btn-primary btn-sm" :disabled="!newProject.trim()" @click="addProject"><Plus class="h-4 w-4" />{{ t('Add') }}</button>
      </div>
    </div>
  </div>
</template>
