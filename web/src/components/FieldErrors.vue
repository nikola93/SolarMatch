<script setup lang="ts">
import { computed } from 'vue'
import { errorMessages } from '../utils/form.ts'

const props = defineProps<{
  // `field.state.meta.errors` as it is: issue objects from the schema, plain text from the server.
  errors: unknown[]
}>()

const messages = computed(() => errorMessages(props.errors))
</script>

<template>
  <p v-for="message in messages" :key="message" class="mt-1 text-sm text-red-600 dark:text-red-400">
    {{ message }}
  </p>
</template>
