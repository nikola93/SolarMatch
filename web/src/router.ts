import { until } from '@vueuse/core'
import { createRouter, createWebHistory } from 'vue-router'
import LoginPage from './auth/pages/LoginPage.vue'
import RegisterPage from './auth/pages/RegisterPage.vue'
import type { Role } from './client'
import ProjectCreatePage from './homeowners/pages/ProjectCreatePage.vue'
import ProjectListPage from './installers/pages/ProjectListPage.vue'
import NotFoundPage from './pages/errors/NotFoundPage.vue'
import HomePage from './pages/HomePage.vue'
import { currentUser, sessionLoaded } from './session'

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
      path: '/installers/projects/list',
      name: 'installers-project-list',
      component: ProjectListPage,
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
