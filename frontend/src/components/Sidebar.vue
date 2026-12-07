<script setup>
import { computed } from 'vue'
import { ExternalLink } from 'lucide-vue-next'
import { NAV } from '../nav'
import { store } from '../store'
import { t } from '../i18n'

const items = computed(() => NAV.filter((n) => !n.admin || store.boot?.is_admin))
</script>

<template>
  <aside class="sticky top-0 z-40 hidden h-screen w-[72px] shrink-0 flex-col items-center gap-4 px-4 pb-6 pt-6 md:flex">
    <router-link v-for="n in items" :key="n.to" :to="n.to" custom v-slot="{ href, navigate, isActive, isExactActive }">
      <a
        :href="href"
        @click="navigate"
        :aria-label="t(n.label)"
        :class="(n.exact ? isExactActive || $route.name === 'new' || $route.name === 'evaluate' : isActive) ? 'rail-active' : 'text-ink hover:bg-[var(--rail-hover)]'"
        class="group relative grid h-10 w-10 place-items-center rounded-full transition"
      >
        <component :is="n.icon" class="h-5 w-5" />
        <span class="tip">{{ t(n.label) }}</span>
      </a>
    </router-link>
    <a href="/app/evaluations" :aria-label="t('Open ERPNext desk')" class="group relative mt-auto grid h-10 w-10 place-items-center rounded-full text-ink hover:bg-[var(--rail-hover)]">
      <ExternalLink class="h-5 w-5" />
      <span class="tip">{{ t('Open ERPNext desk') }}</span>
    </a>
  </aside>

  <nav class="fixed inset-x-3 bottom-3 z-30 flex items-center justify-between gap-1 overflow-x-auto rounded-full bg-panel px-2 py-2 shadow-pill md:hidden dark:shadow-none dark:ring-1 dark:ring-white/10">
    <router-link v-for="n in items" :key="n.to" :to="n.to" custom v-slot="{ href, navigate, isActive, isExactActive }">
      <a :href="href" @click="navigate" :aria-label="t(n.label)" :class="(n.exact ? isExactActive : isActive) ? 'rail-active' : 'text-ink'" class="grid h-11 w-11 shrink-0 place-items-center rounded-full transition">
        <component :is="n.icon" class="h-5 w-5" />
      </a>
    </router-link>
  </nav>
</template>

<style>
.rail-active {
  background: var(--rail-active);
  color: #fff;
}
.tip {
  @apply pointer-events-none absolute start-12 z-40 whitespace-nowrap rounded-lg bg-[#1f1c2e] px-2.5 py-1 text-xs font-medium text-white opacity-0 shadow-lg transition group-hover:opacity-100 dark:bg-white dark:text-[#1f1c2e];
}
</style>
