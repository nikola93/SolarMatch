<script setup lang="ts">
import { useMutation, useQuery, useQueryClient } from '@tanstack/vue-query'
import { toTypedSchema } from '@vee-validate/zod'
import { useForm } from 'vee-validate'
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import {
  installersProjectsGetOptions,
  installersQuotesCreateMutation,
  installersQuotesListQueryKey,
} from '../../client/@tanstack/vue-query.gen'
import { hasErrorType, parseApiErrors } from '../../errors/errors.ts'
import ProjectSummary from '../components/ProjectSummary.vue'
import QuoteFields from '../components/QuoteFields.vue'
import { quoteDetailsSchema } from '../zod/quoteDetails'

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

const { handleSubmit, setErrors } = useForm({ validationSchema: toTypedSchema(quoteDetailsSchema) })

const { mutate, isPending, error } = useMutation({
  ...installersQuotesCreateMutation(),
  onSuccess: async () => {
    await queryClient.invalidateQueries({ queryKey: installersQuotesListQueryKey() })
    return router.push({ name: 'installers-quote-list' })
  },
  onError: (error) => setErrors(parseApiErrors(error).fields),
})

const submit = handleSubmit((values) => mutate({ body: { ...values, project_id: props.projectId } }))
const formErrors = computed(() => parseApiErrors(error.value).form)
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

      <form class="mt-6 space-y-4" novalidate @submit="submit">
        <QuoteFields />

        <p v-for="message in formErrors" :key="message" role="alert" class="text-sm text-red-600 dark:text-red-400">
          {{ message }}
        </p>

        <button
          type="submit"
          class="w-full cursor-pointer rounded-md bg-purple-600 px-4 py-2 font-medium text-white hover:bg-purple-700 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-purple-600 disabled:cursor-default disabled:opacity-60"
          :disabled="isPending"
        >
          {{ isPending ? 'Submitting quote…' : 'Submit quote' }}
        </button>
      </form>
    </template>
  </main>
</template>
