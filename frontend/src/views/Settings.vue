<script setup>
import { ref, computed } from 'vue'
import { Loader2 } from 'lucide-vue-next'
import { call } from '../api'
import { store, toast } from '../store'
import { t } from '../i18n'

const s = ref({ ...store.boot.settings })
const saving = ref(false)
const sumOk = computed(() => Math.abs(Number(s.value.role_weight) + Number(s.value.behavioral_weight) - 100) < 0.01)
const roleT = computed(() => store.boot.templates.filter((x) => x.template_type === 'Role'))
const behT = computed(() => store.boot.templates.filter((x) => x.template_type === 'Behavioral'))
const projT = computed(() => store.boot.templates.filter((x) => x.template_type === 'Project'))

function setRole(v) {
  s.value.role_weight = Number(v)
  s.value.behavioral_weight = 100 - Number(v)
}
async function save() {
  saving.value = true
  try {
    store.boot.settings = await call('save_settings', { data: s.value })
    toast(t('Settings saved'))
  } catch (e) {
    toast(e.message, 'error')
  } finally {
    saving.value = false
  }
}
</script>

<template>
  <div class="mx-auto max-w-3xl">
    <div class="mb-4 flex items-center gap-3">
      <h1 class="text-2xl font-bold">{{ t('Settings') }}</h1>
      <button class="btn btn-primary ms-auto" :disabled="saving || !sumOk" @click="save"><Loader2 v-if="saving" class="h-4 w-4 animate-spin" />{{ t('Save') }}</button>
    </div>
    <section class="card p-6">
      <h2 class="mb-4 font-bold">{{ t('Score weights') }}</h2>
      <input type="range" min="0" max="100" step="5" :value="s.role_weight" @input="setRole($event.target.value)" class="w-full accent-[#4f3ff0]" />
      <div class="mt-3 grid grid-cols-2 gap-4">
        <label><span class="label">{{ t('Role criteria weight') }} %</span><input type="number" v-model.number="s.role_weight" class="input" /></label>
        <label><span class="label">{{ t('Behavioral weight') }} %</span><input type="number" v-model.number="s.behavioral_weight" class="input" /></label>
      </div>
      <p class="mt-2 text-xs" :class="sumOk ? 'text-muted' : 'text-[var(--l1)]'">{{ t('Must add up to 100%.') }}</p>
      <div class="mt-4 grid gap-4 sm:grid-cols-2">
        <label><span class="label">{{ t('Behavioral template') }}</span>
          <select v-model="s.behavioral_template" class="input"><option :value="null">{{ t('None') }}</option><option v-for="x in behT" :key="x.name" :value="x.name">{{ x.name }}</option></select></label>
        <label><span class="label">{{ t('Fallback role template') }}</span>
          <select v-model="s.default_template" class="input"><option :value="null">{{ t('None') }}</option><option v-for="x in roleT" :key="x.name" :value="x.name">{{ x.name }}</option></select>
          <span class="mt-1 block text-xs text-muted">{{ t('Used when a designation is not linked to any template.') }}</span></label>
        <label><span class="label">{{ t('Project criteria template') }}</span>
          <select v-model="s.project_template" class="input"><option :value="null">{{ t('None') }}</option><option v-for="x in projT" :key="x.name" :value="x.name">{{ x.name }}</option></select>
          <span class="mt-1 block text-xs text-muted">{{ t('Criteria rated for every project in project-based evaluations.') }}</span></label>
      </div>
    </section>
    <section class="card mt-4 p-6">
      <h2 class="mb-4 font-bold">{{ t('Rules') }}</h2>
      <div class="grid gap-4 sm:grid-cols-2">
        <label><span class="label">{{ t('Low score threshold') }}</span>
          <select v-model.number="s.low_score_threshold" class="input"><option v-for="n in [1, 2, 3]" :key="n" :value="n">{{ n }}</option></select>
          <span class="mt-1 block text-xs text-muted">{{ t('Ratings at or below this need evidence and an action plan row.') }}</span></label>
        <label><span class="label">{{ t('Review after (days)') }}</span><input type="number" v-model.number="s.review_after_days" class="input" /></label>
      </div>
      <label class="mt-4 flex items-center gap-2 text-sm"><input type="checkbox" v-model="s.allow_indirect_reports" :true-value="1" :false-value="0" class="h-4 w-4 accent-[#4f3ff0]" />{{ t('Managers can evaluate indirect reports') }}</label>
      <label class="mt-3 flex items-center gap-2 text-sm"><input type="checkbox" v-model="s.prevent_overlap" :true-value="1" :false-value="0" class="h-4 w-4 accent-[#4f3ff0]" />{{ t('Prevent overlapping evaluations') }}</label>
    </section>
  </div>
</template>
