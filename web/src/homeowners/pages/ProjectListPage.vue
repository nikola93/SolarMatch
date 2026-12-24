<script setup lang="ts">
import { useQuery } from '@tanstack/vue-query'
import { computed } from 'vue'
import type { ProjectResponse } from '../../client'
import { homeownersProjectsListOptions, homeownersQuotesCountOptions } from '../../client/@tanstack/vue-query.gen'
import { formatDate, formatWholeUsd } from '../../utils/format.ts'
import { PROJECT_STATUS_LABELS } from '../../constants/projectStatuses.ts'
import { ROOF_TYPE_LABELS } from '../../constants/roofTypes.ts'
import { STATE_LABELS } from '../../constants/stateCodes.ts'

const { data, isPending, isError, refetch } = useQuery(homeownersProjectsListOptions())
const projects = computed(() => data.value?.projects ?? [])

const { data: countData } = useQuery(homeownersQuotesCountOptions())
// Null until the counts have loaded. The link then shows no number and stays usable.
const quoteCounts = computed(() => {
  if (!countData.value) {
    return null
  }
  // The server leaves out a project that has no quotes to compare.
  return new Map(countData.value.counts.map((count) => [count.project_id, count.quote_count]))
})

// One quote can be looked at but not compared, and a closed project has nothing left to compare.
function quotesLinkLabel(project: ProjectResponse): string {
  const count = quoteCounts.value?.get(project.id)
  if (count === 1) {
    return 'See the quote'
  }
  const label = project.status === 'open' ? 'Compare quotes' : 'See the quotes'
  return count === undefined ? label : `${label} (${count})`
}
</script>

<template>
  <main class="mx-auto w-full max-w-xl px-4 py-10">
    <RouterLink :to="{ name: 'home' }" class="text-sm text-purple-600 underline dark:text-purple-400">
      Back to home
    </RouterLink>
    <div class="mt-4 flex items-baseline justify-between gap-4">
      <h1 class="text-2xl font-semibold text-gray-900 dark:text-gray-100">My projects</h1>
      <RouterLink :to="{ name: 'homeowners-project-create' }" class="text-sm text-purple-600 underline dark:text-purple-400">
        Create a project
      </RouterLink>
    </div>

    <p v-if="isPending" class="mt-6">Loading projects…</p>
    <p v-else-if="isError" role="alert" class="mt-6 text-sm text-red-600 dark:text-red-400">
      Could not load the projects.
      <button type="button" class="cursor-pointer underline" @click="refetch()">Try again</button>
    </p>
    <p v-else-if="projects.length === 0" class="mt-6">You have no projects yet.</p>
    <ul v-else class="mt-6 space-y-3">
      <li
        v-for="project in projects"
        :key="project.id"
        class="rounded-md border border-gray-300 px-4 py-3 dark:border-gray-700"
      >
        <div class="flex items-baseline justify-between gap-4">
          <h2 class="font-medium text-gray-900 dark:text-gray-100">{{ project.street_address }}</h2>
          <span class="shrink-0 text-sm">{{ PROJECT_STATUS_LABELS[project.status] }}</span>
        </div>
        <p class="mt-1 text-sm">
          {{ STATE_LABELS[project.state] }}, {{ project.zip_code }} ·
          {{ formatWholeUsd(project.average_monthly_bill_usd) }} per month · {{ ROOF_TYPE_LABELS[project.roof_type] }} roof
        </p>
        <p v-if="project.note" class="mt-2 text-sm whitespace-pre-line">{{ project.note }}</p>
        <div class="mt-3 flex items-baseline justify-between gap-4 text-sm">
          <span v-if="quoteCounts && !quoteCounts.has(project.id)" aria-disabled="true" class="opacity-60">
            Compare quotes (0)
          </span>
          <RouterLink
            v-else
            :to="{ name: 'homeowners-quote-compare', params: { projectId: project.id } }"
            class="text-purple-600 underline dark:text-purple-400"
          >
            {{ quotesLinkLabel(project) }}
          </RouterLink>
          <time :datetime="project.created_at">Created {{ formatDate(project.created_at) }}</time>
        </div>
      </li>
    </ul>
  </main>
</template>
