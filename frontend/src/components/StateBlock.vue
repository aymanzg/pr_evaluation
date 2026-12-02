<script setup>
import { AlertTriangle, Inbox } from 'lucide-vue-next'
import { t } from '../i18n'
defineProps({ error: String, title: String, message: String, icon: Object })
defineEmits(['retry'])
</script>

<template>
  <div class="card mx-auto mt-6 flex max-w-xl flex-col items-center px-8 py-12 text-center">
    <div class="mb-4 grid h-14 w-14 place-items-center rounded-2xl" :class="error ? 'bg-red-500/10 text-red-500' : 'bg-brand/10 text-brand'">
      <component :is="icon || (error ? AlertTriangle : Inbox)" class="h-7 w-7" />
    </div>
    <h3 class="text-lg font-bold">{{ title || (error ? t('Something went wrong') : '') }}</h3>
    <p class="mt-1 text-sm text-muted">{{ error || message }}</p>
    <slot />
    <button v-if="error" class="btn mt-5" @click="$emit('retry')">{{ t('Retry') }}</button>
  </div>
</template>
