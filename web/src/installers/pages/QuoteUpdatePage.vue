<script setup lang="ts">
import { useMutation, useQuery, useQueryClient } from '@tanstack/vue-query'
import { toTypedSchema } from '@vee-validate/zod'
import { until } from '@vueuse/core'
import { useForm } from 'vee-validate'
import { computed, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import {
  installersQuotesGetOptions,
  installersQuotesListQueryKey,
  installersQuotesUpdateMutation,
} from '../../client/@tanstack/vue-query.gen'
import { hasErrorType, parseApiErrors } from '../../errors/errors.ts'
import ProjectSummary from '../components/ProjectSummary.vue'
import QuoteFields from '../components/QuoteFields.vue'
import { quoteDetailsSchema } from '../zod/quoteDetails'

const props = defineProps<{
  quoteId: number
}>()

const router = useRouter()
const queryClient = useQueryClient()

const {
  data,
  isPending: isLoading,
  error: loadError,
  refetch,
} = useQuery(
  computed(() => ({
    ...installersQuotesGetOptions({ body: { quote_id: props.quoteId } }),
    // Not kept after leaving the page: the form must start from what the server has now.
    gcTime: 0,
  })),
)
const quote = computed(() => data.value?.quote)
const isMissing = computed(() => hasErrorType(loadError.value, 'quote_not_found'))

const { handleSubmit, setErrors, resetForm } = useForm({ validationSchema: toTypedSchema(quoteDetailsSchema) })

// Each input registers itself with an empty value when it appears, which would overwrite values
// set earlier. So the form is filled once, after the quote has loaded and the inputs are on screen.
async function fillForm() {
  await until(quote).toBeTruthy()
  await nextTick()
  if (!quote.value) {
    return
  }
  resetForm({
    values: {
      system_size_kw: quote.value.system_size_kw,
      total_price_usd: quote.value.total_price_usd,
      panel_manufacturer: quote.value.panel_manufacturer,
      panel_count: quote.value.panel_count,
      warranty_years: quote.value.warranty_years,
      estimated_annual_production_kwh: quote.value.estimated_annual_production_kwh,
      message: quote.value.message,
    },
  })
}
fillForm()

const { mutate, isPending, error } = useMutation({
  ...installersQuotesUpdateMutation(),
  onSuccess: async () => {
    await queryClient.invalidateQueries({ queryKey: installersQuotesListQueryKey() })
    return router.push({ name: 'installers-quote-list' })
  },
  onError: (error) => setErrors(parseApiErrors(error).fields),
})

const submit = handleSubmit((values) => mutate({ body: { ...values, quote_id: props.quoteId } }))
const formErrors = computed(() => parseApiErrors(error.value).form)
</script>

<template>
  <main class="mx-auto w-full max-w-xl px-4 py-10">
    <RouterLink :to="{ name: 'installers-quote-list' }" class="text-sm text-purple-600 underline dark:text-purple-400">
      Back to my quotes
    </RouterLink>
    <h1 class="mt-4 text-2xl font-semibold text-gray-900 dark:text-gray-100">Edit quote</h1>

    <p v-if="isLoading" class="mt-6">Loading the quote…</p>
    <p v-else-if="isMissing" class="mt-6">This quote does not exist.</p>
    <p v-else-if="!quote" role="alert" class="mt-6 text-sm text-red-600 dark:text-red-400">
      Could not load the quote.
      <button type="button" class="cursor-pointer underline" @click="refetch()">Try again</button>
    </p>
    <p v-else-if="quote.status !== 'pending'" class="mt-6">Only a pending quote can be edited.</p>
    <template v-else>
      <ProjectSummary
        :project="quote.project"
        class="mt-6 rounded-md border border-gray-300 px-4 py-3 dark:border-gray-700"
      />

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
          {{ isPending ? 'Saving quote…' : 'Save quote' }}
        </button>
      </form>
    </template>
  </main>
</template>
