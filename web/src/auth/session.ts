import { ref } from 'vue'
import { authMe, type UserResponse } from '../client'

export const currentUser = ref<UserResponse | null>(null)
export const sessionLoaded = ref(false)

export async function loadCurrentUser(): Promise<void> {
  const { data, response } = await authMe()
  if (!data && response?.status !== 401) {
    throw new Error('Could not load the current user')
  }
  currentUser.value = data?.user ?? null
  sessionLoaded.value = true
}
