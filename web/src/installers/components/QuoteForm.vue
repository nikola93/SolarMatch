<script setup lang="ts">
import { revalidateLogic, useForm } from '@tanstack/vue-form'
import { computed, watch } from 'vue'
import FieldErrors from '../../components/FieldErrors.vue'
import FieldLabel from '../../components/FieldLabel.vue'
import TextareaInput from '../../components/TextareaInput.vue'
import TextInput from '../../components/TextInput.vue'
import { parseApiErrors } from '../../errors/errors.ts'
import { showServerErrors } from '../../utils/form.ts'
import { emptyQuoteDetails, type QuoteDetails, quoteDetailsSchema, type QuoteDetailsValues } from '../zod/quoteDetails'

const props = defineProps<{
  // What the form starts with. Read once, when the form appears; empty when left out.
  initialValues?: QuoteDetailsValues
  submitLabel: string
  pendingLabel: string
  isPending: boolean
  // The error of the page's mutation, when the last submit failed.
  error: unknown
}>()

const emit = defineEmits<{
  submit: [values: QuoteDetails]
  // Any change to a field, so the page can drop the error of its last submit.
  edit: []
}>()

// Capitalised because the template uses it as a tag, <Form.Field>, and WebStorm only follows such
// a tag into the library when the name before the dot starts with a capital.
const Form = useForm({
  defaultValues: props.initialValues ?? emptyQuoteDetails,
  // Nothing is checked before the first submit attempt; after it, on every change.
  validationLogic: revalidateLogic(),
  validators: { onDynamic: quoteDetailsSchema },
  listeners: { onChange: () => emit('edit') },
  onSubmit: ({ value }) => emit('submit', quoteDetailsSchema.parse(value)),
})

watch(
  () => props.error,
  (error) => {
    if (error) {
      showServerErrors(Form, error)
    }
  },
)
const formErrors = computed(() => parseApiErrors(props.error).form)
</script>

<template>
  <form class="space-y-4" novalidate @submit.prevent="Form.handleSubmit()">
    <div class="grid grid-cols-2 gap-4">
      <Form.Field name="system_size_kw" v-slot="{ field }">
        <div>
          <FieldLabel :for="field.name">System size (kW)</FieldLabel>
          <TextInput
            :id="field.name"
            :name="field.name"
            type="text"
            numeric="decimal"
            :model-value="field.state.value"
            :aria-invalid="!field.state.meta.isValid"
            @update:model-value="field.handleChange"
            @blur="field.handleBlur"
          />
          <FieldErrors :errors="field.state.meta.errors" />
        </div>
      </Form.Field>
      <Form.Field name="total_price_usd" v-slot="{ field }">
        <div>
          <FieldLabel :for="field.name">Total price (USD)</FieldLabel>
          <TextInput
            :id="field.name"
            :name="field.name"
            type="text"
            numeric="decimal"
            :model-value="field.state.value"
            :aria-invalid="!field.state.meta.isValid"
            @update:model-value="field.handleChange"
            @blur="field.handleBlur"
          />
          <FieldErrors :errors="field.state.meta.errors" />
        </div>
      </Form.Field>
    </div>
    <div class="grid grid-cols-2 gap-4">
      <Form.Field name="panel_manufacturer" v-slot="{ field }">
        <div>
          <FieldLabel :for="field.name">Panel manufacturer</FieldLabel>
          <TextInput
            :id="field.name"
            :name="field.name"
            type="text"
            :model-value="field.state.value"
            :aria-invalid="!field.state.meta.isValid"
            @update:model-value="field.handleChange"
            @blur="field.handleBlur"
          />
          <FieldErrors :errors="field.state.meta.errors" />
        </div>
      </Form.Field>
      <Form.Field name="panel_count" v-slot="{ field }">
        <div>
          <FieldLabel :for="field.name">Number of panels</FieldLabel>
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
    </div>
    <div class="grid grid-cols-2 gap-4">
      <Form.Field name="warranty_years" v-slot="{ field }">
        <div>
          <FieldLabel :for="field.name">Warranty (years)</FieldLabel>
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
      <Form.Field name="estimated_annual_production_kwh" v-slot="{ field }">
        <div>
          <FieldLabel :for="field.name">Annual production (kWh)</FieldLabel>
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
    </div>
    <Form.Field name="message" v-slot="{ field }">
      <div>
        <FieldLabel :for="field.name">Message (optional)</FieldLabel>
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
      {{ isPending ? pendingLabel : submitLabel }}
    </button>
  </form>
</template>
