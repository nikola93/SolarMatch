<script setup lang="ts">
import { useField } from 'vee-validate'
import { useId } from 'vue'

// Attributes such as type and autocomplete go to the <input>, not to the wrapping <div>.
defineOptions({ inheritAttrs: false })

const props = defineProps<{
  name: string
  label: string
}>()

// Joins the form created by useForm() in the page, under the given field name.
const { value, errors, meta, handleBlur } = useField<string>(() => props.name, undefined, { initialValue: '' })
const id = useId()
</script>

<template>
  <div>
    <label :for="id" class="block text-sm font-medium text-gray-900 dark:text-gray-100">{{ label }}</label>
    <input
      :id="id"
      v-model="value"
      v-bind="$attrs"
      :name="name"
      :aria-invalid="meta.touched && errors.length > 0"
      class="mt-1 block w-full rounded-md border border-gray-300 bg-white px-3 py-2 text-gray-900 focus-visible:outline-2 focus-visible:outline-purple-600 dark:border-gray-700 dark:bg-gray-900 dark:text-gray-100"
      @blur="handleBlur($event, true)"
    />
    <template v-if="meta.touched">
      <p v-for="error in errors" :key="error" class="mt-1 text-sm text-red-600 dark:text-red-400">
        {{ error }}
      </p>
    </template>
  </div>
</template>
