<script setup lang="ts">
import { useMutation } from '@tanstack/vue-query'
import { useRouter } from 'vue-router'
import { authLogoutMutation } from '../client/@tanstack/vue-query.gen'
import { currentUser } from '../auth/session.ts'

const router = useRouter()

const { mutate: logout, isPending, isError } = useMutation({
  ...authLogoutMutation(),
  onSuccess: () => {
    currentUser.value = null
    return router.push({ name: 'login' })
  },
})
</script>

<template>
  <main class="mx-auto w-full max-w-xl px-4 py-10">
    <h1 class="text-2xl font-semibold text-gray-900 dark:text-gray-100">SolarMatch</h1>
    <p v-if="currentUser" class="mt-2">Logged in as {{ currentUser.email }} ({{ currentUser.role }}).</p>

    <p v-if="currentUser?.role === 'homeowner'" class="mt-6 flex gap-6">
      <RouterLink :to="{ name: 'homeowners-project-list' }" class="text-purple-600 underline dark:text-purple-400">
        My projects
      </RouterLink>
      <RouterLink :to="{ name: 'homeowners-project-create' }" class="text-purple-600 underline dark:text-purple-400">
        Create a project
      </RouterLink>
    </p>
    <p v-else-if="currentUser?.role === 'installer'" class="mt-6 flex gap-6">
      <RouterLink :to="{ name: 'installers-project-list' }" class="text-purple-600 underline dark:text-purple-400">
        Browse open projects
      </RouterLink>
      <RouterLink :to="{ name: 'installers-quote-list' }" class="text-purple-600 underline dark:text-purple-400">
        My quotes
      </RouterLink>
    </p>

    <button
      type="button"
      class="mt-6 cursor-pointer rounded-md bg-purple-600 px-4 py-2 font-medium text-white hover:bg-purple-700 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-purple-600 disabled:cursor-default disabled:opacity-60"
      :disabled="isPending"
      @click="logout({})"
    >
      {{ isPending ? 'Logging out…' : 'Log out' }}
    </button>
    <p v-if="isError" role="alert" class="mt-2 text-sm text-red-600 dark:text-red-400">
      Could not log out. Please try again.
    </p>
  </main>
</template>
