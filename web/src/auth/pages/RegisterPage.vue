<script setup lang="ts">
import { revalidateLogic, useForm } from '@tanstack/vue-form'
import { useMutation } from '@tanstack/vue-query'
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { homeownersRegister, installersRegister, type Role } from '../../client'
import FieldErrors from '../../components/FieldErrors.vue'
import FieldLabel from '../../components/FieldLabel.vue'
import TextInput from '../../components/TextInput.vue'
import { parseApiErrors } from '../../errors/errors.ts'
import { showServerErrors } from '../../utils/form.ts'
import { currentUser } from '../session.ts'
import { emptyRegister, type RegisterValues, registerSchema } from '../zod/register'

const ROLES: { value: Role; label: string }[] = [
  { value: 'homeowner', label: 'Homeowner' },
  { value: 'installer', label: 'Installer' },
]

const router = useRouter()

const { mutate, isPending, error, reset } = useMutation({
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
  onError: (error) => showServerErrors(Form, error),
})

// A message from the server is about what was sent, so it goes away with the next edit.
function clearServerError() {
  if (error.value) {
    reset()
  }
}

// Capitalised because the template uses it as a tag, <Form.Field>, and WebStorm only follows such
// a tag into the library when the name before the dot starts with a capital.
const Form = useForm({
  defaultValues: emptyRegister,
  // Nothing is checked before the first submit attempt; after it, on every change.
  validationLogic: revalidateLogic(),
  validators: { onDynamic: registerSchema },
  listeners: { onChange: clearServerError },
  onSubmit: ({ value }) => mutate(registerSchema.parse(value)),
})
// A ref that follows one value of the form, here to show the company name only to installers.
const role = Form.useSelector((state) => state.values.role)
const formErrors = computed(() => parseApiErrors(error.value).form)
</script>

<template>
  <main class="mx-auto w-full max-w-sm px-4 py-10">
    <h1 class="text-2xl font-semibold text-gray-900 dark:text-gray-100">Create an account</h1>

    <form class="mt-6 space-y-4" novalidate @submit.prevent="Form.handleSubmit()">
      <Form.Field name="role" v-slot="{ field }">
        <fieldset>
          <legend class="text-sm font-medium text-gray-900 dark:text-gray-100">You are a</legend>
          <div class="mt-1 grid grid-cols-2 rounded-md border border-gray-300 p-1 dark:border-gray-700">
            <label
              v-for="option in ROLES"
              :key="option.value"
              class="cursor-pointer rounded px-3 py-1.5 text-center font-medium has-checked:bg-purple-600 has-checked:text-white has-focus-visible:outline-2 has-focus-visible:outline-offset-2 has-focus-visible:outline-purple-600"
            >
              <input
                type="radio"
                :name="field.name"
                :value="option.value"
                :checked="field.state.value === option.value"
                class="sr-only"
                @change="field.handleChange(option.value)"
              />
              {{ option.label }}
            </label>
          </div>
        </fieldset>
      </Form.Field>

      <Form.Field v-if="role === 'installer'" name="company_name" v-slot="{ field }">
        <div>
          <FieldLabel :for="field.name">Company name</FieldLabel>
          <TextInput
            :id="field.name"
            :name="field.name"
            type="text"
            autocomplete="organization"
            :model-value="field.state.value"
            :aria-invalid="!field.state.meta.isValid"
            @update:model-value="field.handleChange"
            @blur="field.handleBlur"
          />
          <FieldErrors :errors="field.state.meta.errors" />
        </div>
      </Form.Field>
      <Form.Field name="email" v-slot="{ field }">
        <div>
          <FieldLabel :for="field.name">Email</FieldLabel>
          <TextInput
            :id="field.name"
            :name="field.name"
            type="email"
            autocomplete="email"
            :model-value="field.state.value"
            :aria-invalid="!field.state.meta.isValid"
            @update:model-value="field.handleChange"
            @blur="field.handleBlur"
          />
          <FieldErrors :errors="field.state.meta.errors" />
        </div>
      </Form.Field>
      <Form.Field name="password" v-slot="{ field }">
        <div>
          <FieldLabel :for="field.name">Password</FieldLabel>
          <TextInput
            :id="field.name"
            :name="field.name"
            type="password"
            autocomplete="new-password"
            :model-value="field.state.value"
            :aria-invalid="!field.state.meta.isValid"
            @update:model-value="field.handleChange"
            @blur="field.handleBlur"
          />
          <FieldErrors :errors="field.state.meta.errors" />
        </div>
      </Form.Field>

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
