import { createRouter, createWebHistory } from 'vue-router'
import ItemsPage from './components/ItemsPage.vue'
import NotFoundPage from './components/NotFoundPage.vue'

export const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', name: 'items', component: ItemsPage },
    { path: '/:pathMatch(.*)*', name: 'not-found', component: NotFoundPage },
  ],
})
