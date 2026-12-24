<script setup lang="ts">
import type { QuoteStatus } from '../client'
import { QUOTE_STATUS_LABELS } from '../constants/quoteStatuses.ts'

defineProps<{
  status: QuoteStatus
}>()

const COLORS: Record<QuoteStatus, string> = {
  pending: 'border-gray-400 text-gray-700 dark:border-gray-600 dark:text-gray-300',
  accepted: 'border-green-600 text-green-700 dark:border-green-500 dark:text-green-400',
  declined: 'border-red-600 text-red-700 dark:border-red-500 dark:text-red-400',
  withdrawn: 'border-gray-300 text-gray-500 dark:border-gray-700 dark:text-gray-500',
}
</script>

<template>
  <span class="inline-block shrink-0 rounded-full border px-2 py-0.5 text-xs font-medium" :class="COLORS[status]">
    {{ QUOTE_STATUS_LABELS[status] }}
  </span>
</template>
