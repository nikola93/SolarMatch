<script setup lang="ts">
import { useMutation } from '@tanstack/vue-query'
import { toTypedSchema } from '@vee-validate/zod'
import { useForm } from 'vee-validate'
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { homeownersRegister, installersRegister, type Role } from '../../client'
import FormField from '../../components/FormField.vue'
import { parseApiErrors } from '../../errors/errors.ts'
import { currentUser } from '../session.ts'
import { type RegisterValues, registerSchema } from '../zod/register'

const ROLES: { value: Role; label: string }[] = [
  { value: 'homeowner', label: 'Homeowner' },
  { value: 'installer', label: 'Installer' },
]

const router = useRouter()

const { handleSubmit, setErrors, defineField } = useForm({
  validationSchema: toTypedSchema(registerSchema),
  initialValues: { role: 'homeowner' },
})
const [role] = defineField('role')

const { mutate, isPending, error } = useMutation({
  mutationFn: (values: RegisterValues) =>
    values.role === 'homeowner'
      ? homeownersRegister({
          body: { email: values.email, password: values.password },
          throwOnError: true,
        })
      : installersRegister({
          body: { email: values.email, password: values.password, company_name: values.company_name },
          throwOnError: true,
        }),
  onSuccess: ({ data }) => {
    currentUser.value = data.user
    return router.push({ name: 'home' })
  },
  onError: (error) => setErrors(parseApiErrors(error).fields),
})

const submit = handleSubmit((values) => mutate(values))
const formErrors = computed(() => parseApiErrors(error.value).form)
</script>

<template>
  <main class="mx-auto w-full max-w-sm px-4 py-10">
    <h1 class="text-2xl font-semibold text-gray-900 dark:text-gray-100">Create an account</h1>

    <form class="mt-6 space-y-4" novalidate @submit="submit">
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
        name="company_name"
        label="Company name"
        type="text"
        autocomplete="organization"
      />
      <FormField name="email" label="Email" type="email" autocomplete="email" />
      <FormField name="password" label="Password" type="password" autocomplete="new-password" />

      <p v-for="message in formErrors" :key="message" role="alert" class="text-sm text-red-600 dark:text-red-400">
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
