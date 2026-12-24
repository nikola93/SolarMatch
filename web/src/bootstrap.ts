import { ref } from 'vue'
import { initApi } from './api/api.ts'
import { loadCurrentUser } from './auth/session.ts'

export function useBootstrap() {
  const status = ref<'loading' | 'ready' | 'error'>('loading')
  const retrying = ref(false)

  async function bootstrap() {
    try {
      await initApi()
      await loadCurrentUser()
      status.value = 'ready'
    } catch (error) {
      console.error(error)
      status.value = 'error'
    }
  }

  async function retry() {
    retrying.value = true
    await bootstrap()
    retrying.value = false
  }

  void bootstrap()

  return { status, retrying, retry }
}
