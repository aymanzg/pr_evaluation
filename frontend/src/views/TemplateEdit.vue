<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ArrowLeft, ArrowRight, Plus, X, ArrowUp, ArrowDown, Loader2 } from 'lucide-vue-next'
import { call } from '../api'
import { store, toast } from '../store'
import { t, lang } from '../i18n'
import StateBlock from '../components/StateBlock.vue'

const route = useRoute()
const router = useRouter()
const isNew = route.params.name === 'new'
const tpl = ref(null)
const designations = ref([])
const error = ref(null)
const saving = ref(false)
const addDesig = ref('')

async function load() {
  try {
    const list = await call('list_templates')
    designations.value = list.designations
    tpl.value = isNew
      ? { template_name: '', template_type: 'Role', is_active: 1, focus: '', designations: [], criteria: [{ criterion: '', description: '', weight: 1 }] }
      : await call('get_template', { name: route.params.name })
  } catch (e) {
    error.value = e.message
  }
}
onMounted(load)

const totalWeight = computed(() => (tpl.value?.criteria || []).reduce((a, c) => a + (Number(c.weight) || 0), 0))
const freeDesignations = computed(() => designations.value.filter((d) => !tpl.value.designations.includes(d)))

function move(i, d) {
  const c = tpl.value.criteria
  const j = i + d
  if (j < 0 || j >= c.length) return
  ;[c[i], c[j]] = [c[j], c[i]]
}
function pickDesig() {
  if (addDesig.value) tpl.value.designations.push(addDesig.value)
  addDesig.value = ''
}
async function save() {
  saving.value = true
  try {
    const res = await call('save_template', { data: tpl.value })
    toast(t('Template saved'))
    store.boot = await call('boot')
    if (isNew) router.replace(`/evaluation/templates/${encodeURIComponent(res.name)}`)
    else tpl.value = res
  } catch (e) {
    toast(e.message, 'error')
  } finally {
    saving.value = false
  }
}
</script>

<template>
  <StateBlock v-if="error" :error="error" @retry="load" />
  <div v-else-if="!tpl" class="skeleton h-96 rounded-panel" />
  <div v-else class="mx-auto max-w-4xl">
    <div class="mb-4 flex items-center gap-3">
      <button class="icon-btn" @click="router.push('/evaluation/templates')"><ArrowRight v-if="lang === 'ar'" class="h-5 w-5" /><ArrowLeft v-else class="h-5 w-5" /></button>
      <h1 class="truncate text-2xl font-bold" dir="auto">{{ isNew ? t('New template') : tpl.name }}</h1>
      <button class="btn btn-primary ms-auto" :disabled="saving" @click="save"><Loader2 v-if="saving" class="h-4 w-4 animate-spin" />{{ t('Save') }}</button>
    </div>

    <section class="card p-6">
      <div class="grid gap-4 sm:grid-cols-[1fr_180px_120px]">
        <label><span class="label">{{ t('Template name') }}</span><input v-model="tpl.template_name" :disabled="!isNew" class="input" dir="auto" /></label>
        <label><span class="label">{{ t('Type') }}</span>
          <select v-model="tpl.template_type" class="input"><option value="Role">{{ t('Role') }}</option><option value="Behavioral">{{ t('Behavioral') }}</option><option value="Project">{{ t('Projects') }}</option></select></label>
        <label class="flex items-end gap-2 pb-2.5 text-sm"><input type="checkbox" v-model="tpl.is_active" :true-value="1" :false-value="0" class="h-4 w-4 accent-[#4f3ff0]" />{{ t('Active') }}</label>
      </div>
      <label class="mt-4 block"><span class="label">{{ t('Focus') }}</span><textarea v-model="tpl.focus" rows="2" class="input" dir="auto" /></label>
      <div v-if="tpl.template_type === 'Role'" class="mt-4">
        <span class="label">{{ t('Applies to designations') }}</span>
        <div class="flex flex-wrap items-center gap-2">
          <span v-for="(d, i) in tpl.designations" :key="d" class="chip bg-[var(--l4)]/10 py-1 text-[var(--l4)]">
            {{ d }}<button @click="tpl.designations.splice(i, 1)"><X class="h-3 w-3" /></button>
          </span>
          <select v-model="addDesig" @change="pickDesig" class="input h-8 w-56 text-xs">
            <option value="">{{ t('Add designation…') }}</option>
            <option v-for="d in freeDesignations" :key="d" :value="d">{{ d }}</option>
          </select>
        </div>
      </div>
    </section>

    <section class="card mt-4 p-6">
      <div class="mb-4 flex items-center justify-between">
        <h2 class="font-bold">{{ t('Criteria') }} <span class="tnum text-sm font-normal text-muted">({{ tpl.criteria.length }} · {{ t('Weight') }} {{ totalWeight }})</span></h2>
        <button class="btn btn-sm" @click="tpl.criteria.push({ criterion: '', description: '', weight: 1 })"><Plus class="h-4 w-4" />{{ t('Add criterion') }}</button>
      </div>
      <div v-for="(c, i) in tpl.criteria" :key="i" class="mb-3 rounded-2xl border border-line p-4">
        <div class="flex items-start gap-2">
          <span class="tnum mt-2 w-6 shrink-0 text-center text-xs font-bold text-muted">{{ i + 1 }}</span>
          <div class="min-w-0 flex-1 space-y-2">
            <input v-model="c.criterion" class="input h-9 font-semibold" :placeholder="t('Criterion')" dir="auto" />
            <textarea v-model="c.description" rows="2" class="input text-xs" :placeholder="t('What to evaluate')" dir="auto" />
          </div>
          <label class="w-20 shrink-0"><span class="label">{{ t('Weight') }}</span><input type="number" min="0.1" step="0.5" v-model.number="c.weight" class="input h-9 text-center" /></label>
          <div class="flex shrink-0 flex-col">
            <button class="icon-btn h-7 w-7" @click="move(i, -1)"><ArrowUp class="h-3.5 w-3.5" /></button>
            <button class="icon-btn h-7 w-7" @click="move(i, 1)"><ArrowDown class="h-3.5 w-3.5" /></button>
            <button class="icon-btn h-7 w-7 text-[var(--l1)]" @click="tpl.criteria.splice(i, 1)"><X class="h-3.5 w-3.5" /></button>
          </div>
        </div>
      </div>
    </section>
  </div>
</template>
