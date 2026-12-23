<script setup lang="ts">
import { useMutation } from '@tanstack/vue-query'
import { computed, ref } from 'vue'
import { useRouter } from 'vue-router'
import { authLoginMutation } from '../client/@tanstack/vue-query.gen'
import { parseApiErrors } from '../errors'
import { currentUser } from '../session'
import FormField from './FormField.vue'

const router = useRouter()

const email = ref('')
const password = ref('')

const { mutate, isPending, error } = useMutation({
  ...authLoginMutation(),
  onSuccess: ({ user }) => {
    currentUser.value = user
    return router.push({ name: 'home' })
  },
})

const errors = computed(() => parseApiErrors(error.value))

function messagesFor(field: string | null): string[] {
  return errors.value.filter((e) => e.field === field).map((e) => e.message)
}
</script>

<template>
  <main class="mx-auto w-full max-w-sm px-4 py-10">
    <h1 class="text-2xl font-semibold text-center text-gray-900 dark:text-gray-100">Log in</h1>

    <form class="mt-6 space-y-4" @submit.prevent="mutate({ body: { email, password } })">
      <FormField
        v-model="email"
        label="Email"
        :errors="messagesFor('email')"
        type="email"
        autocomplete="email"
        required
      />
      <FormField
        v-model="password"
        label="Password"
        :errors="messagesFor('password')"
        type="password"
        autocomplete="current-password"
        maxlength="128"
        required
      />

      <p v-for="message in messagesFor(null)" :key="message" role="alert" class="text-sm text-red-600 dark:text-red-400">
        {{ message }}
      </p>

      <button
        type="submit"
        class="w-full cursor-pointer rounded-md bg-purple-600 px-4 py-2 font-medium text-white hover:bg-purple-700 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-purple-600 disabled:cursor-default disabled:opacity-60"
        :disabled="isPending"
      >
        {{ isPending ? 'Logging in…' : 'Log in' }}
      </button>
    </form>

    <p class="mt-6 text-center text-sm">
      No account yet?
      <RouterLink :to="{ name: 'register' }" class="text-purple-600 underline dark:text-purple-400">
        Create one
      </RouterLink>
    </p>
  </main>
</template>
