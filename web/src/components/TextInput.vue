<script setup lang="ts">
type Numeric = 'digits' | 'decimal'

const props = defineProps<{
  modelValue: string
  // Limits what can be typed: digits only, or digits with one point and up to two decimals.
  numeric?: Numeric
}>()

const emit = defineEmits<{
  'update:modelValue': [value: string]
}>()

const KEEP: Record<Numeric, (text: string) => string> = {
  digits: (text) => text.replace(/\D/g, ''),
  decimal: (text) => {
    const [whole, ...decimals] = text.replace(/[^\d.]/g, '').split('.')
    return decimals.length > 0 ? `${whole}.${decimals.join('').slice(0, 2)}` : whole
  },
}

// Runs after the browser has changed the input, so it also covers pasted and dropped text.
function onInput(event: Event) {
  const input = event.target as HTMLInputElement
  if (props.numeric) {
    const keep = KEEP[props.numeric]
    const kept = keep(input.value)
    if (kept !== input.value) {
      // Writing to the input moves the caret to the end, so it is put back where the typing was.
      const caret = Math.min(keep(input.value.slice(0, input.selectionStart ?? input.value.length)).length, kept.length)
      input.value = kept
      input.setSelectionRange(caret, caret)
    }
  }
  emit('update:modelValue', input.value)
}
</script>

<template>
  <input
    :value="modelValue"
    :inputmode="numeric && (numeric === 'digits' ? 'numeric' : 'decimal')"
    class="mt-1 block h-10.5 w-full rounded-md border border-gray-300 bg-white px-3 py-2 text-gray-900 focus-visible:outline-2 focus-visible:outline-purple-600 dark:border-gray-700 dark:bg-gray-900 dark:text-gray-100"
    @input="onInput"
  />
</template>
