import { until } from '@vueuse/core'
import { createRouter, createWebHistory } from 'vue-router'
import LoginPage from '../auth/pages/LoginPage.vue'
import RegisterPage from '../auth/pages/RegisterPage.vue'
import type { Role } from '../client'
import ProjectCreatePage from '../homeowners/pages/ProjectCreatePage.vue'
import HomeownerProjectListPage from '../homeowners/pages/ProjectListPage.vue'
import QuoteComparePage from '../homeowners/pages/QuoteComparePage.vue'
import InstallerProjectListPage from '../installers/pages/ProjectListPage.vue'
import QuoteCreatePage from '../installers/pages/QuoteCreatePage.vue'
import QuoteListPage from '../installers/pages/QuoteListPage.vue'
import QuoteUpdatePage from '../installers/pages/QuoteUpdatePage.vue'
import NotFoundPage from '../errors/pages/NotFoundPage.vue'
import HomePage from '../homepage/HomePage.vue'
import { currentUser, sessionLoaded } from '../auth/session.ts'

declare module 'vue-router' {
  interface RouteMeta {
    requiresAuth?: boolean
    guestOnly?: boolean
    role?: Role
  }
}

export const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/login', name: 'login', component: LoginPage, meta: { guestOnly: true } },
    { path: '/register', name: 'register', component: RegisterPage, meta: { guestOnly: true } },
    { path: '/', name: 'home', component: HomePage, meta: { requiresAuth: true } },
    {
      path: '/homeowners/projects/create',
      name: 'homeowners-project-create',
      component: ProjectCreatePage,
      meta: { requiresAuth: true, role: 'homeowner' },
    },
    {
      path: '/homeowners/projects/list',
      name: 'homeowners-project-list',
      component: HomeownerProjectListPage,
      meta: { requiresAuth: true, role: 'homeowner' },
    },
    {
      path: '/homeowners/quotes/compare/:projectId(\\d+)',
      name: 'homeowners-quote-compare',
      component: QuoteComparePage,
      props: (route) => ({ projectId: Number(route.params.projectId) }),
      meta: { requiresAuth: true, role: 'homeowner' },
    },
    {
      path: '/installers/projects/list',
      name: 'installers-project-list',
      component: InstallerProjectListPage,
      meta: { requiresAuth: true, role: 'installer' },
    },
    {
      path: '/installers/quotes/create/:projectId(\\d+)',
      name: 'installers-quote-create',
      component: QuoteCreatePage,
      props: (route) => ({ projectId: Number(route.params.projectId) }),
      meta: { requiresAuth: true, role: 'installer' },
    },
    {
      path: '/installers/quotes/list',
      name: 'installers-quote-list',
      component: QuoteListPage,
      meta: { requiresAuth: true, role: 'installer' },
    },
    {
      path: '/installers/quotes/update/:quoteId(\\d+)',
      name: 'installers-quote-update',
      component: QuoteUpdatePage,
      props: (route) => ({ quoteId: Number(route.params.quoteId) }),
      meta: { requiresAuth: true, role: 'installer' },
    },
    { path: '/:pathMatch(.*)*', name: 'not-found', component: NotFoundPage },
  ],
})

router.beforeEach(async (to) => {
  // The first navigation starts before the app has asked the server who is logged in.
  await until(sessionLoaded).toBe(true)

  if (to.meta.requiresAuth && !currentUser.value) {
    return { name: 'login' }
  }
  if (to.meta.guestOnly && currentUser.value) {
    return { name: 'home' }
  }
  if (to.meta.role && currentUser.value?.role !== to.meta.role) {
    return { name: 'home' }
  }
})
