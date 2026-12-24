<script setup lang="ts">
import { revalidateLogic, useForm } from '@tanstack/vue-form'
import { useMutation } from '@tanstack/vue-query'
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { authLoginMutation } from '../../client/@tanstack/vue-query.gen'
import FieldErrors from '../../components/FieldErrors.vue'
import FieldLabel from '../../components/FieldLabel.vue'
import TextInput from '../../components/TextInput.vue'
import { parseApiErrors } from '../../errors/errors.ts'
import { showServerErrors } from '../../utils/form.ts'
import { currentUser } from '../session.ts'
import { loginSchema } from '../zod/login'

const router = useRouter()

const { mutate, isPending, error, reset } = useMutation({
  ...authLoginMutation(),
  onSuccess: ({ user }) => {
    currentUser.value = user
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
  defaultValues: { email: '', password: '' },
  // Nothing is checked before the first submit attempt; after it, on every change.
  validationLogic: revalidateLogic(),
  validators: { onDynamic: loginSchema },
  listeners: { onChange: clearServerError },
  onSubmit: ({ value }) => mutate({ body: loginSchema.parse(value) }),
})
const formErrors = computed(() => parseApiErrors(error.value).form)
</script>

<template>
  <main class="mx-auto w-full max-w-sm px-4 py-10">
    <h1 class="text-2xl font-semibold text-center text-gray-900 dark:text-gray-100">Log in</h1>

    <form class="mt-6 space-y-4" novalidate @submit.prevent="Form.handleSubmit()">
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
            autocomplete="current-password"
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
