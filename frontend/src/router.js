import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  { path: '/evaluation', name: 'home', component: () => import('./views/Home.vue'), meta: { title: 'My Team' } },
  { path: '/evaluation/new', name: 'new', component: () => import('./views/NewEvaluation.vue'), meta: { title: 'New Evaluation' } },
  { path: '/evaluation/e/:name', name: 'evaluate', component: () => import('./views/Evaluate.vue'), meta: { title: 'Performance Evaluation' } },
  { path: '/evaluation/list', name: 'list', component: () => import('./views/Evaluations.vue'), meta: { title: 'All Evaluations' } },
  { path: '/evaluation/cycles', name: 'cycles', component: () => import('./views/Cycles.vue'), meta: { title: 'Cycles' } },
  { path: '/evaluation/cycles/:name', name: 'cycle', component: () => import('./views/CycleDetail.vue'), meta: { title: 'Cycles' } },
  { path: '/evaluation/analysis', name: 'analysis', component: () => import('./views/Analysis.vue'), meta: { title: 'Analysis' } },
  { path: '/evaluation/templates', name: 'templates', component: () => import('./views/Templates.vue'), meta: { title: 'Templates', admin: true } },
  { path: '/evaluation/templates/:name', name: 'template', component: () => import('./views/TemplateEdit.vue'), meta: { title: 'Templates', admin: true } },
  { path: '/evaluation/people', name: 'people', component: () => import('./views/People.vue'), meta: { title: 'Employees & Roles', admin: true } },
  { path: '/evaluation/settings', name: 'settings', component: () => import('./views/Settings.vue'), meta: { title: 'Settings', admin: true } },
  { path: '/evaluation/:pathMatch(.*)*', redirect: '/evaluation' },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior: (to, from, saved) => saved || { top: 0 },
})
export default router
