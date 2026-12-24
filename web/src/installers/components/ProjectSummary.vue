<script setup lang="ts">
import type { ProjectSummaryResponse } from '../../client'
import { formatWholeUsd } from '../../utils/format.ts'
import { ROOF_TYPE_LABELS } from '../../constants/roofTypes.ts'
import { STATE_LABELS } from '../../constants/stateCodes.ts'

defineProps<{
  project: ProjectSummaryResponse
}>()
</script>

<template>
  <div>
    <div class="flex items-baseline justify-between gap-4">
      <h2 class="font-medium text-gray-900 dark:text-gray-100">
        {{ STATE_LABELS[project.state] }}, {{ project.zip_code }}
      </h2>
      <!-- Whatever the page puts between the tags lands here: a date, a status. -->
      <slot />
    </div>
    <p class="mt-1 text-sm">
      {{ formatWholeUsd(project.average_monthly_bill_usd) }} per month · {{ ROOF_TYPE_LABELS[project.roof_type] }} roof
    </p>
    <p v-if="project.note" class="mt-2 text-sm whitespace-pre-line">{{ project.note }}</p>
  </div>
</template>
