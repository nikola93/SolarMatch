<script setup lang="ts">
import { revalidateLogic, useForm } from '@tanstack/vue-form'
import { useMutation } from '@tanstack/vue-query'
import { computed } from 'vue'
import { homeownersProjectsCreateMutation } from '../../client/@tanstack/vue-query.gen'
import FieldErrors from '../../components/FieldErrors.vue'
import FieldLabel from '../../components/FieldLabel.vue'
import SelectInput from '../../components/SelectInput.vue'
import TextareaInput from '../../components/TextareaInput.vue'
import TextInput from '../../components/TextInput.vue'
import { parseApiErrors } from '../../errors/errors.ts'
import { ROOF_TYPE_LABELS } from '../../constants/roofTypes.ts'
import { STATE_LABELS } from '../../constants/stateCodes.ts'
import { showServerErrors } from '../../utils/form.ts'
import { emptyProjectCreate, projectCreateSchema } from '../zod/projectCreate'

const {
  mutate,
  isPending,
  error,
  reset,
  data: created,
} = useMutation({
  ...homeownersProjectsCreateMutation(),
  onSuccess: () => Form.reset(),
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
  defaultValues: emptyProjectCreate,
  // Nothing is checked before the first submit attempt; after it, on every change.
  validationLogic: revalidateLogic(),
  validators: { onDynamic: projectCreateSchema },
  listeners: { onChange: clearServerError },
  onSubmit: ({ value }) => mutate({ body: projectCreateSchema.parse(value) }),
})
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

    <form class="mt-6 space-y-4" novalidate @submit.prevent="Form.handleSubmit()">
      <Form.Field name="street_address" v-slot="{ field }">
        <div>
          <FieldLabel :for="field.name">Street address</FieldLabel>
          <TextInput
            :id="field.name"
            :name="field.name"
            type="text"
            autocomplete="street-address"
            :model-value="field.state.value"
            :aria-invalid="!field.state.meta.isValid"
            @update:model-value="field.handleChange"
            @blur="field.handleBlur"
          />
          <FieldErrors :errors="field.state.meta.errors" />
        </div>
      </Form.Field>
      <div class="grid grid-cols-2 gap-4">
        <Form.Field name="zip_code" v-slot="{ field }">
          <div>
            <FieldLabel :for="field.name">ZIP code</FieldLabel>
            <TextInput
              :id="field.name"
              :name="field.name"
              type="text"
              numeric="digits"
              autocomplete="postal-code"
              :model-value="field.state.value"
              :aria-invalid="!field.state.meta.isValid"
              @update:model-value="field.handleChange"
              @blur="field.handleBlur"
            />
            <FieldErrors :errors="field.state.meta.errors" />
          </div>
        </Form.Field>
        <Form.Field name="state" v-slot="{ field }">
          <div>
            <FieldLabel :for="field.name">State</FieldLabel>
            <SelectInput
              :id="field.name"
              :name="field.name"
              placeholder="Choose…"
              :options="STATE_LABELS"
              :model-value="field.state.value"
              :aria-invalid="!field.state.meta.isValid"
              @update:model-value="field.handleChange"
              @blur="field.handleBlur"
            />
            <FieldErrors :errors="field.state.meta.errors" />
          </div>
        </Form.Field>
      </div>
      <Form.Field name="average_monthly_bill_usd" v-slot="{ field }">
        <div>
          <FieldLabel :for="field.name">Average monthly electric bill (USD)</FieldLabel>
          <TextInput
            :id="field.name"
            :name="field.name"
            type="text"
            numeric="digits"
            :model-value="field.state.value"
            :aria-invalid="!field.state.meta.isValid"
            @update:model-value="field.handleChange"
            @blur="field.handleBlur"
          />
          <FieldErrors :errors="field.state.meta.errors" />
        </div>
      </Form.Field>
      <Form.Field name="roof_type" v-slot="{ field }">
        <div>
          <FieldLabel :for="field.name">Roof type</FieldLabel>
          <SelectInput
            :id="field.name"
            :name="field.name"
            placeholder="Choose…"
            :options="ROOF_TYPE_LABELS"
            :model-value="field.state.value"
            :aria-invalid="!field.state.meta.isValid"
            @update:model-value="field.handleChange"
            @blur="field.handleBlur"
          />
          <FieldErrors :errors="field.state.meta.errors" />
        </div>
      </Form.Field>
      <Form.Field name="note" v-slot="{ field }">
        <div>
          <FieldLabel :for="field.name">Note (optional)</FieldLabel>
          <TextareaInput
            :id="field.name"
            :name="field.name"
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
        {{ isPending ? 'Creating project…' : 'Create project' }}
      </button>
    </form>
  </main>
</template>
