<script setup>
import { ref } from 'vue'
import { Moon, Sun, Languages, Star } from 'lucide-vue-next'
import { store } from '../store'
import { t, lang, setLang } from '../i18n'
import Avatar from './Avatar.vue'

const dark = ref(document.documentElement.classList.contains('dark'))
function toggleTheme() {
  dark.value = !dark.value
  document.documentElement.classList.toggle('dark', dark.value)
  try {
    localStorage.setItem('eval:theme', JSON.stringify(dark.value ? 'dark' : 'light'))
  } catch (e) {
    /* ignore */
  }
}
</script>

<template>
  <header class="flex h-16 items-center gap-3 px-4 sm:px-6">
    <router-link to="/evaluation" class="flex items-center gap-2.5">
      <span class="grid h-9 w-9 place-items-center rounded-xl bg-brand text-white"><Star class="h-5 w-5" fill="currentColor" /></span>
      <span class="text-lg font-bold">{{ t('Evaluations') }}</span>
    </router-link>
    <div class="ms-auto flex items-center gap-1">
      <button class="flex h-9 items-center gap-1.5 whitespace-nowrap rounded-full px-3 text-sm font-medium transition hover:bg-[var(--rail-hover)]" @click="setLang(lang === 'ar' ? 'en' : 'ar')" :aria-label="t('Language')">
        <Languages class="h-4 w-4" />{{ lang === 'ar' ? 'English' : 'العربية' }}
      </button>
      <button class="icon-btn" @click="toggleTheme" :aria-label="dark ? t('Light mode') : t('Dark mode')">
        <Sun v-if="dark" class="h-5 w-5" /><Moon v-else class="h-5 w-5" />
      </button>
      <div v-if="store.boot" class="ms-2 flex items-center gap-2">
        <Avatar :name="store.boot.full_name" :image="store.boot.user_image" size="sm" />
        <span class="hidden text-sm font-medium sm:inline">{{ store.boot.full_name }}</span>
      </div>
    </div>
  </header>
</template>
