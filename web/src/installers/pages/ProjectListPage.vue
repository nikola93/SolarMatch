<script setup lang="ts">
import { useQuery } from '@tanstack/vue-query'
import { computed, ref, useId } from 'vue'
import type { StateCode } from '../../client'
import { installersProjectsListOptions } from '../../client/@tanstack/vue-query.gen'
import { formatDate } from '../../utils/format.ts'
import { STATE_LABELS } from '../../constants/stateCodes.ts'
import ProjectSummary from '../components/ProjectSummary.vue'

const state = ref<StateCode | ''>('')
const stateId = useId()

// The filter is part of the query key, so choosing another state fetches again.
const { data, isPending, isError, refetch } = useQuery(
  computed(() => installersProjectsListOptions({ body: state.value ? { state: state.value } : {} })),
)
const projects = computed(() => data.value?.projects ?? [])
</script>

<template>
  <main class="mx-auto w-full max-w-xl px-4 py-10">
    <RouterLink :to="{ name: 'home' }" class="text-sm text-purple-600 underline dark:text-purple-400">
      Back to home
    </RouterLink>
    <h1 class="mt-4 text-2xl font-semibold text-gray-900 dark:text-gray-100">Open projects</h1>

    <label :for="stateId" class="mt-6 block text-sm font-medium text-gray-900 dark:text-gray-100">State</label>
    <select
      :id="stateId"
      v-model="state"
      class="mt-1 block w-full rounded-md border border-gray-300 bg-white px-3 py-2 text-gray-900 focus-visible:outline-2 focus-visible:outline-purple-600 dark:border-gray-700 dark:bg-gray-900 dark:text-gray-100"
    >
      <option value="">All states</option>
      <option v-for="(label, code) in STATE_LABELS" :key="code" :value="code">{{ label }}</option>
    </select>

    <p v-if="isPending" class="mt-6">Loading projects…</p>
    <p v-else-if="isError" role="alert" class="mt-6 text-sm text-red-600 dark:text-red-400">
      Could not load the projects.
      <button type="button" class="cursor-pointer underline" @click="refetch()">Try again</button>
    </p>
    <p v-else-if="projects.length === 0" class="mt-6">
      No open projects {{ state ? `in ${STATE_LABELS[state]}` : 'yet' }}.
    </p>
    <ul v-else class="mt-6 space-y-3">
      <li
        v-for="project in projects"
        :key="project.id"
        class="rounded-md border border-gray-300 px-4 py-3 dark:border-gray-700"
      >
        <ProjectSummary :project="project">
          <time :datetime="project.created_at" class="shrink-0 text-sm">
            {{ formatDate(project.created_at) }}
          </time>
        </ProjectSummary>
        <RouterLink
          :to="{ name: 'installers-quote-create', params: { projectId: project.id } }"
          class="mt-3 inline-block text-sm text-purple-600 underline dark:text-purple-400"
        >
          Submit a quote
        </RouterLink>
      </li>
    </ul>
  </main>
</template>
