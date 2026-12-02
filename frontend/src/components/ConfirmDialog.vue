<script setup>
import { store } from '../store'
import { t } from '../i18n'
import Modal from './Modal.vue'
function done(v) {
  const c = store.confirm
  store.confirm = null
  c && c.resolve(v)
}
</script>

<template>
  <Modal v-if="store.confirm" :title="t('Performance Evaluation')" @close="done(false)">
    <p class="py-2 text-sm leading-relaxed">{{ store.confirm.message }}</p>
    <template #footer>
      <button class="btn" @click="done(false)">{{ t('Cancel') }}</button>
      <button class="btn" :class="store.confirm.danger ? 'bg-[var(--l1)] text-white hover:bg-[var(--l1)]' : 'btn-primary'" @click="done(true)">
        {{ store.confirm.okLabel || t('Yes') }}
      </button>
    </template>
  </Modal>
</template>
