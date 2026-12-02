<script setup>
import { ref, onMounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import Sidebar from './components/Sidebar.vue'
import Topbar from './components/Topbar.vue'
import StateBlock from './components/StateBlock.vue'
import Toasts from './components/Toasts.vue'
import { call } from './api'
import { store } from './store'
import { t, lang } from './i18n'

const route = useRoute()
const bootError = ref(null)

async function boot() {
  bootError.value = null
  try {
    store.boot = await call('boot')
    store.ready = true
  } catch (e) {
    bootError.value = e.message
  }
}
onMounted(boot)

watch(
  () => [route.meta.title, lang.value],
  () => {
    document.title = `${t(route.meta.title || 'Evaluations')} · ${t('Evaluations')}`
  },
  { immediate: true },
)
</script>

<template>
  <div class="min-h-screen">
    <Topbar />
    <div class="flex">
      <Sidebar />
      <main class="min-w-0 flex-1 px-4 pb-28 pt-2 sm:px-6 md:pb-10 md:ps-2">
        <StateBlock v-if="bootError" :error="bootError" @retry="boot" />
        <div v-else-if="!store.ready" class="space-y-4 pt-4">
          <div class="skeleton h-36 rounded-panel" />
          <div class="grid grid-cols-2 gap-4 lg:grid-cols-4"><div v-for="i in 4" :key="i" class="skeleton h-24 rounded-panel" /></div>
        </div>
        <StateBlock
          v-else-if="route.meta.admin && !store.boot.is_admin"
          :title="t('Admins only')"
          :message="t('Something went wrong')"
        />
        <router-view v-else v-slot="{ Component }">
          <component :is="Component" :key="route.fullPath" />
        </router-view>
      </main>
    </div>
    <Toasts />
  </div>
</template>
