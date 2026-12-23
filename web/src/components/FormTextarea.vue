<script setup lang="ts">
import { useField, useSubmitCount } from 'vee-validate'
import { useId } from 'vue'

const props = defineProps<{
  name: string
  label: string
}>()

const { value, errors } = useField<string>(() => props.name, undefined, { initialValue: '' })
const submitCount = useSubmitCount()
const id = useId()
</script>

<template>
  <div>
    <label :for="id" class="block text-sm font-medium text-gray-900 dark:text-gray-100">{{ label }}</label>
    <textarea
      :id="id"
      v-model="value"
      :name="name"
      rows="4"
      :aria-invalid="submitCount > 0 && errors.length > 0"
      class="mt-1 block w-full rounded-md border border-gray-300 bg-white px-3 py-2 text-gray-900 focus-visible:outline-2 focus-visible:outline-purple-600 dark:border-gray-700 dark:bg-gray-900 dark:text-gray-100"
    />
    <template v-if="submitCount > 0">
      <p v-for="error in errors" :key="error" class="mt-1 text-sm text-red-600 dark:text-red-400">
        {{ error }}
      </p>
    </template>
  </div>
</template>
