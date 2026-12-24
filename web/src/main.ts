import { VueQueryPlugin, type VueQueryPluginOptions } from '@tanstack/vue-query'
import { createApp } from 'vue'
import './style.css'
import App from './App.vue'
import { isErrorResponse } from './errors/errors.ts'
import { router } from './api/router.ts'

const queryOptions: VueQueryPluginOptions = {
  queryClientConfig: {
    defaultOptions: {
      queries: {
        // An answer from the server, such as "not found", will be the same on a retry.
        retry: (failureCount, error) => !isErrorResponse(error) && failureCount < 3,
      },
    },
  },
}

createApp(App).use(VueQueryPlugin, queryOptions).use(router).mount('#app')
