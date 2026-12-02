import { reactive } from 'vue'

export const store = reactive({
  boot: null,
  ready: false,
  evaluator: null, // admins can switch to another manager's team
  // admins/viewers see their own evaluations first, then can switch to the whole company
  scope: (() => { try { return localStorage.getItem('pe-scope') || 'mine' } catch (e) { return 'mine' } })(),
  toasts: [],
  confirm: null,
})

let seq = 0
export function toast(message, tone = 'ok') {
  const id = ++seq
  store.toasts.push({ id, message, tone })
  setTimeout(() => {
    const i = store.toasts.findIndex((t) => t.id === id)
    if (i >= 0) store.toasts.splice(i, 1)
  }, tone === 'error' ? 6000 : 3200)
}

/** Promise-based confirm dialog rendered by components/ConfirmDialog.vue */
export function confirmDialog(message, { danger = false, okLabel = null } = {}) {
  return new Promise((resolve) => {
    store.confirm = { message, danger, okLabel, resolve }
  })
}
