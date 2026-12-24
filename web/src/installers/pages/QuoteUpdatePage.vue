<script setup lang="ts">
import { useMutation, useQuery, useQueryClient } from '@tanstack/vue-query'
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import type { QuoteWithProjectResponse } from '../../client'
import {
  installersQuotesGetOptions,
  installersQuotesListQueryKey,
  installersQuotesUpdateMutation,
} from '../../client/@tanstack/vue-query.gen'
import { hasErrorType } from '../../errors/errors.ts'
import ProjectSummary from '../components/ProjectSummary.vue'
import QuoteForm from '../components/QuoteForm.vue'
import type { QuoteDetailsValues } from '../zod/quoteDetails'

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

const { mutate, isPending, error, reset } = useMutation({
  ...installersQuotesUpdateMutation(),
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

// The form holds every field as text, so the stored numbers are turned into text for it.
function toFormValues(quote: QuoteWithProjectResponse): QuoteDetailsValues {
  return {
    system_size_kw: quote.system_size_kw,
    total_price_usd: quote.total_price_usd,
    panel_manufacturer: quote.panel_manufacturer,
    panel_count: String(quote.panel_count),
    warranty_years: String(quote.warranty_years),
    estimated_annual_production_kwh: String(quote.estimated_annual_production_kwh),
    message: quote.message,
  }
}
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

      <QuoteForm
        class="mt-6"
        :initial-values="toFormValues(quote)"
        submit-label="Save quote"
        pending-label="Saving quote…"
        :is-pending="isPending"
        :error="error"
        @edit="clearServerError"
        @submit="(values) => mutate({ body: { ...values, quote_id: quoteId } })"
      />
    </template>
  </main>
</template>
