<script setup lang="ts">
import { useMutation } from '@tanstack/vue-query'
import { toTypedSchema } from '@vee-validate/zod'
import { useForm } from 'vee-validate'
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { authLoginMutation } from '../../client/@tanstack/vue-query.gen'
import FormField from '../../components/FormField.vue'
import { parseApiErrors } from '../../errors/errors.ts'
import { currentUser } from '../session.ts'
import { loginSchema } from '../zod/login'

const router = useRouter()

const { handleSubmit, setErrors } = useForm({ validationSchema: toTypedSchema(loginSchema) })

const { mutate, isPending, error } = useMutation({
  ...authLoginMutation(),
  onSuccess: ({ user }) => {
    currentUser.value = user
    return router.push({ name: 'home' })
  },
  onError: (error) => setErrors(parseApiErrors(error).fields),
})

const submit = handleSubmit((values) => mutate({ body: values }))
const formErrors = computed(() => parseApiErrors(error.value).form)
</script>

<template>
  <main class="mx-auto w-full max-w-sm px-4 py-10">
    <h1 class="text-2xl font-semibold text-center text-gray-900 dark:text-gray-100">Log in</h1>

    <form class="mt-6 space-y-4" novalidate @submit="submit">
      <FormField name="email" label="Email" type="email" autocomplete="email" />
      <FormField name="password" label="Password" type="password" autocomplete="current-password" />

      <p v-for="message in formErrors" :key="message" role="alert" class="text-sm text-red-600 dark:text-red-400">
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
