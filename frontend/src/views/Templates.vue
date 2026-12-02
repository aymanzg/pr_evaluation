<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { Plus, Search, AlertTriangle } from 'lucide-vue-next'
import { call } from '../api'
import { t } from '../i18n'
import StateBlock from '../components/StateBlock.vue'

const router = useRouter()
const data = ref(null)
const error = ref(null)
const q = ref('')
async function load() {
  try {
    data.value = await call('list_templates')
  } catch (e) {
    error.value = e.message
  }
}
onMounted(load)
const rows = computed(() => (data.value?.templates || []).filter((r) => !q.value || r.name.toLowerCase().includes(q.value.toLowerCase())))
</script>

<template>
  <div>
    <div class="mb-4 flex flex-wrap items-center gap-3">
      <h1 class="text-2xl font-bold">{{ t('Role templates') }}</h1>
      <div class="ms-auto flex items-center gap-2">
        <div class="relative"><Search class="pointer-events-none absolute start-3 top-3 h-4 w-4 text-muted" /><input v-model="q" class="input w-56 bg-panel ps-9" :placeholder="t('Search')" /></div>
        <button class="btn btn-primary" @click="router.push('/evaluation/templates/new')"><Plus class="h-4 w-4" />{{ t('New template') }}</button>
      </div>
    </div>
    <StateBlock v-if="error" :error="error" @retry="load" />
    <div v-else-if="!data" class="grid gap-4 md:grid-cols-2 xl:grid-cols-3"><div v-for="i in 6" :key="i" class="skeleton h-36 rounded-panel" /></div>
    <div v-else class="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
      <router-link v-for="r in rows" :key="r.name" :to="`/evaluation/templates/${encodeURIComponent(r.name)}`" class="card flex flex-col p-5 transition hover:-translate-y-0.5 hover:shadow-pill" :class="r.is_active ? '' : 'opacity-60'">
        <div class="flex items-start justify-between gap-2">
          <h3 class="font-bold" dir="ltr">{{ r.name }}</h3>
          <span class="chip shrink-0" :class="r.template_type === 'Behavioral' ? 'bg-[var(--l2)]/10 text-[var(--l2)]' : r.template_type === 'Project' ? 'bg-[var(--l4)]/10 text-[var(--l4)]' : 'bg-brand/10 text-brand'">{{ t(r.template_type === 'Behavioral' ? 'Behavioral' : r.template_type === 'Project' ? 'Projects' : 'Role') }}</span>
        </div>
        <p class="mt-2 line-clamp-2 text-xs text-muted" dir="ltr">{{ r.focus }}</p>
        <div class="mt-auto flex flex-wrap items-center gap-1.5 pt-4">
          <span class="chip bg-field">{{ t('{0} criteria', r.criteria_count) }}</span>
          <span v-for="d in r.designations" :key="d" class="chip bg-[var(--l4)]/10 text-[var(--l4)]">{{ d }}</span>
          <span v-if="r.template_type === 'Role' && !r.designations.length" class="chip text-[var(--l2)]"><AlertTriangle class="h-3 w-3" />{{ t('Not linked to any designation') }}</span>
          <span v-if="!r.is_active" class="chip bg-field text-muted">{{ t('Inactive') }}</span>
        </div>
      </router-link>
    </div>
  </div>
</template>
