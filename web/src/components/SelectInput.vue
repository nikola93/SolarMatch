<script setup lang="ts" generic="T extends string">
defineProps<{
  // '' while nothing is chosen.
  modelValue: T | ''
  placeholder: string
  // Stored value to the text shown for it.
  options: Record<T, string>
}>()

const emit = defineEmits<{
  'update:modelValue': [value: T]
}>()
</script>

<template>
  <select
    :value="modelValue"
    class="mt-1 block h-10.5 w-full rounded-md border border-gray-300 bg-white px-3 py-2 text-gray-900 focus-visible:outline-2 focus-visible:outline-purple-600 dark:border-gray-700 dark:bg-gray-900 dark:text-gray-100"
    @change="emit('update:modelValue', ($event.target as HTMLSelectElement).value as T)"
  >
    <option value="" disabled>{{ placeholder }}</option>
    <option v-for="(optionLabel, optionValue) in options" :key="optionValue" :value="optionValue">
      {{ optionLabel }}
    </option>
  </select>
</template>
