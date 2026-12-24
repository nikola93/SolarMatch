<script setup lang="ts">
import { useMutation, useQuery, useQueryClient } from '@tanstack/vue-query'
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import {
  installersProjectsGetOptions,
  installersQuotesCreateMutation,
  installersQuotesListQueryKey,
} from '../../client/@tanstack/vue-query.gen'
import { hasErrorType } from '../../errors/errors.ts'
import ProjectSummary from '../components/ProjectSummary.vue'
import QuoteForm from '../components/QuoteForm.vue'

const props = defineProps<{
  projectId: number
}>()

const router = useRouter()
const queryClient = useQueryClient()

const {
  data,
  isPending: isLoading,
  error: loadError,
  refetch,
} = useQuery(computed(() => installersProjectsGetOptions({ body: { project_id: props.projectId } })))
const project = computed(() => data.value?.project)
// The server answers "not found" for a closed project as well: an installer only sees open ones.
const isNotOpen = computed(() => hasErrorType(loadError.value, 'project_not_found'))

const { mutate, isPending, error, reset } = useMutation({
  ...installersQuotesCreateMutation(),
  onSuccess: async () => {
    await queryClient.invalidateQueries({ queryKey: installersQuotesListQueryKey() })
    return router.push({ name: 'installers-quote-list' })
  },
})

// A message from the server is about what was sent, so it goes away with the next edit.
function clearServerError() {
  if (error.value) {
    reset()
  }
}
</script>

<template>
  <main class="mx-auto w-full max-w-xl px-4 py-10">
    <RouterLink :to="{ name: 'installers-project-list' }" class="text-sm text-purple-600 underline dark:text-purple-400">
      Back to open projects
    </RouterLink>
    <h1 class="mt-4 text-2xl font-semibold text-gray-900 dark:text-gray-100">Submit a quote</h1>

    <p v-if="isLoading" class="mt-6">Loading the project…</p>
    <p v-else-if="isNotOpen" class="mt-6">This project is not open for quotes.</p>
    <p v-else-if="!project" role="alert" class="mt-6 text-sm text-red-600 dark:text-red-400">
      Could not load the project.
      <button type="button" class="cursor-pointer underline" @click="refetch()">Try again</button>
    </p>
    <template v-else>
      <ProjectSummary :project="project" class="mt-6 rounded-md border border-gray-300 px-4 py-3 dark:border-gray-700" />

      <QuoteForm
        class="mt-6"
        submit-label="Submit quote"
        pending-label="Submitting quote…"
        :is-pending="isPending"
        :error="error"
        @edit="clearServerError"
        @submit="(values) => mutate({ body: { ...values, project_id: projectId } })"
      />
    </template>
  </main>
</template>
