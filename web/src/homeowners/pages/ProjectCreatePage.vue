<script setup lang="ts">
import { useMutation } from '@tanstack/vue-query'
import { toTypedSchema } from '@vee-validate/zod'
import { useForm } from 'vee-validate'
import { computed } from 'vue'
import { homeownersProjectsCreateMutation } from '../../client/@tanstack/vue-query.gen'
import FormField from '../../components/FormField.vue'
import FormSelect from '../../components/FormSelect.vue'
import FormTextarea from '../../components/FormTextarea.vue'
import { parseApiErrors } from '../../errors/errors.ts'
import { ROOF_TYPE_LABELS } from '../../constants/roofTypes.ts'
import { STATE_LABELS } from '../../constants/stateCodes.ts'
import { projectCreateSchema } from '../zod/projectCreate'

const { handleSubmit, setErrors, resetForm } = useForm({ validationSchema: toTypedSchema(projectCreateSchema) })

const {
  mutate,
  isPending,
  error,
  data: created,
} = useMutation({
  ...homeownersProjectsCreateMutation(),
  onSuccess: () => resetForm(),
  onError: (error) => setErrors(parseApiErrors(error).fields),
})

const submit = handleSubmit((values) => mutate({ body: values }))
const formErrors = computed(() => parseApiErrors(error.value).form)
</script>

<template>
  <main class="mx-auto w-full max-w-sm px-4 py-10">
    <RouterLink :to="{ name: 'home' }" class="text-sm text-purple-600 underline dark:text-purple-400">
      Back to home
    </RouterLink>
    <h1 class="mt-4 text-2xl font-semibold text-gray-900 dark:text-gray-100">Create a project</h1>
    <p class="mt-2 text-sm">Installers see everything except your street address.</p>

    <p v-if="created" role="status" class="mt-6 rounded-md border border-green-600 px-3 py-2 text-sm text-green-700 dark:border-green-500 dark:text-green-400">
      Project created for {{ created.project.street_address }}, {{ created.project.state }}
      {{ created.project.zip_code }}.
    </p>

    <form class="mt-6 space-y-4" novalidate @submit="submit">
      <FormField name="street_address" label="Street address" type="text" autocomplete="street-address" />
      <div class="grid grid-cols-2 gap-4">
        <FormField name="zip_code" label="ZIP code" type="text" inputmode="numeric" autocomplete="postal-code" />
        <FormSelect name="state" label="State" placeholder="Choose…" :options="STATE_LABELS" />
      </div>
      <FormField
        name="average_monthly_bill_usd"
        label="Average monthly electric bill (USD)"
        type="text"
        inputmode="numeric"
      />
      <FormSelect name="roof_type" label="Roof type" placeholder="Choose…" :options="ROOF_TYPE_LABELS" />
      <FormTextarea name="note" label="Note (optional)" />

      <p v-for="message in formErrors" :key="message" role="alert" class="text-sm text-red-600 dark:text-red-400">
        {{ message }}
      </p>

      <button
        type="submit"
        class="w-full cursor-pointer rounded-md bg-purple-600 px-4 py-2 font-medium text-white hover:bg-purple-700 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-purple-600 disabled:cursor-default disabled:opacity-60"
        :disabled="isPending"
      >
        {{ isPending ? 'Creating project…' : 'Create project' }}
      </button>
    </form>
  </main>
</template>
