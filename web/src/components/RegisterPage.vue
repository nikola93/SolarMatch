<script setup lang="ts">
import { useMutation } from '@tanstack/vue-query'
import { computed, ref } from 'vue'
import { useRouter } from 'vue-router'
import { homeownersRegister, installersRegister, type Role } from '../client'
import { parseApiErrors } from '../errors'
import { currentUser } from '../session'
import FormField from './FormField.vue'

const ROLES: { value: Role; label: string }[] = [
  { value: 'homeowner', label: 'Homeowner' },
  { value: 'installer', label: 'Installer' },
]

const router = useRouter()

const role = ref<Role>('homeowner')
const email = ref('')
const password = ref('')
const companyName = ref('')

const { mutate, isPending, error } = useMutation({
  mutationFn: () =>
    role.value === 'homeowner'
      ? homeownersRegister({
          body: { email: email.value, password: password.value },
          throwOnError: true,
        })
      : installersRegister({
          body: { email: email.value, password: password.value, company_name: companyName.value },
          throwOnError: true,
        }),
  onSuccess: ({ data }) => {
    currentUser.value = data.user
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
    <h1 class="text-2xl font-semibold text-gray-900 dark:text-gray-100">Create an account</h1>

    <form class="mt-6 space-y-4" @submit.prevent="mutate()">
      <fieldset>
        <legend class="text-sm font-medium text-gray-900 dark:text-gray-100">You are a</legend>
        <div class="mt-1 grid grid-cols-2 rounded-md border border-gray-300 p-1 dark:border-gray-700">
          <label
            v-for="option in ROLES"
            :key="option.value"
            class="cursor-pointer rounded px-3 py-1.5 text-center font-medium has-checked:bg-purple-600 has-checked:text-white has-focus-visible:outline-2 has-focus-visible:outline-offset-2 has-focus-visible:outline-purple-600"
          >
            <input v-model="role" type="radio" :value="option.value" class="sr-only" />
            {{ option.label }}
          </label>
        </div>
      </fieldset>

      <FormField
        v-if="role === 'installer'"
        v-model="companyName"
        label="Company name"
        :errors="messagesFor('company_name')"
        type="text"
        autocomplete="organization"
        maxlength="200"
        required
      />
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
        autocomplete="new-password"
        minlength="8"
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
        {{ isPending ? 'Creating account…' : 'Create account' }}
      </button>
    </form>

    <p class="mt-6 text-center text-sm">
      Already have an account?
      <RouterLink :to="{ name: 'login' }" class="text-purple-600 underline dark:text-purple-400">Log in</RouterLink>
    </p>
  </main>
</template>
