<script setup lang="ts">
import { keepPreviousData, useMutation, useQuery, useQueryClient } from '@tanstack/vue-query'
import { computed, ref, useId } from 'vue'
import type { QuoteSort, QuoteWithInstallerResponse } from '../../client'
import {
  homeownersProjectsGetOptions,
  homeownersProjectsGetQueryKey,
  homeownersProjectsListQueryKey,
  homeownersQuotesAcceptMutation,
  homeownersQuotesListOptions,
  homeownersQuotesListQueryKey,
} from '../../client/@tanstack/vue-query.gen'
import QuoteStatusBadge from '../../components/QuoteStatusBadge.vue'
import { hasErrorType, parseApiErrors } from '../../errors/errors.ts'
import { formatNumber, formatUsd, formatYears } from '../../utils/format.ts'
import { QUOTE_SORT_LABELS } from '../../constants/quoteSorts.ts'
import { STATE_LABELS } from '../../constants/stateCodes.ts'

const props = defineProps<{
  projectId: number
}>()

const queryClient = useQueryClient()

const {
  data: projectData,
  isPending: isProjectLoading,
  error: projectError,
  refetch: refetchProject,
} = useQuery(computed(() => homeownersProjectsGetOptions({ body: { project_id: props.projectId } })))
const project = computed(() => projectData.value?.project)
const isProjectMissing = computed(() => hasErrorType(projectError.value, 'project_not_found'))

const sort = ref<QuoteSort>('total_price')
const sortId = useId()

const { data, isPending, isError, refetch } = useQuery(
  computed(() => ({
    ...homeownersQuotesListOptions({ body: { project_id: props.projectId, sort: sort.value } }),
    enabled: project.value !== undefined,
    // Keeps the table on screen while the next sort order is being fetched.
    placeholderData: keepPreviousData,
  })),
)
const quotes = computed(() => data.value?.quotes ?? [])

const best = computed(() => {
  // With a single quote there is nothing to compare it with.
  if (quotes.value.length < 2) {
    return null
  }
  return {
    totalPrice: Math.min(...quotes.value.map((quote) => Number(quote.total_price_usd))),
    pricePerWatt: Math.min(...quotes.value.map((quote) => Number(quote.price_per_watt_usd))),
    warranty: Math.max(...quotes.value.map((quote) => quote.warranty_years)),
  }
})

type Row = {
  label: string
  value: (quote: QuoteWithInstallerResponse) => string
  bestTag?: string
  isBest?: (quote: QuoteWithInstallerResponse) => boolean
}

const rows: Row[] = [
  {
    label: 'Total price',
    value: (quote) => formatUsd(quote.total_price_usd),
    bestTag: 'Lowest',
    isBest: (quote) => Number(quote.total_price_usd) === best.value?.totalPrice,
  },
  {
    label: 'Price per watt',
    value: (quote) => formatUsd(quote.price_per_watt_usd),
    bestTag: 'Lowest',
    isBest: (quote) => Number(quote.price_per_watt_usd) === best.value?.pricePerWatt,
  },
  {
    label: 'Warranty',
    value: (quote) => formatYears(quote.warranty_years),
    bestTag: 'Longest',
    isBest: (quote) => quote.warranty_years === best.value?.warranty,
  },
  { label: 'System size', value: (quote) => `${quote.system_size_kw} kW` },
  { label: 'Panel manufacturer', value: (quote) => quote.panel_manufacturer },
  { label: 'Number of panels', value: (quote) => formatNumber(quote.panel_count) },
  {
    label: 'Annual production',
    value: (quote) => `${formatNumber(quote.estimated_annual_production_kwh)} kWh`,
  },
]

const hasMessages = computed(() => quotes.value.some((quote) => quote.message))
const canAccept = computed(() => quotes.value.some((quote) => quote.status === 'pending'))

// Accepting declines every other quote and cannot be undone, so the button first asks for a second click.
const confirmingId = ref<number | null>(null)

const {
  mutate: accept,
  isPending: isAccepting,
  error: acceptError,
} = useMutation({
  ...homeownersQuotesAcceptMutation(),
  // Also after a failure: the quote may have been withdrawn or edited in the meantime.
  onSettled: async () => {
    await Promise.all([
      // Without a sort in the key, this matches the list of this project in every sort order.
      queryClient.invalidateQueries({ queryKey: homeownersQuotesListQueryKey({ body: { project_id: props.projectId } }) }),
      queryClient.invalidateQueries({ queryKey: homeownersProjectsGetQueryKey({ body: { project_id: props.projectId } }) }),
      queryClient.invalidateQueries({ queryKey: homeownersProjectsListQueryKey() }),
    ])
    confirmingId.value = null
  },
})
const acceptErrors = computed(() => parseApiErrors(acceptError.value).form)

// The first column stays in place while the quote columns scroll sideways under it.
const LABEL_CELL =
  'sticky left-0 z-10 w-24 min-w-24 border-r border-b border-gray-300 bg-white px-2 py-3 text-left align-top font-normal sm:w-40 sm:min-w-40 sm:px-4 dark:border-gray-700 dark:bg-gray-950'
const QUOTE_CELL =
  'w-30 min-w-30 border-b border-gray-300 px-2 py-3 text-left align-top break-words sm:w-56 sm:min-w-56 sm:px-4 dark:border-gray-700'
</script>

<template>
  <main class="mx-auto w-full max-w-6xl px-4 py-10">
    <RouterLink :to="{ name: 'homeowners-project-list' }" class="text-sm text-purple-600 underline dark:text-purple-400">
      Back to my projects
    </RouterLink>
    <h1 class="mt-4 text-2xl font-semibold text-gray-900 dark:text-gray-100">Compare quotes</h1>

    <p v-if="isProjectLoading" class="mt-6">Loading the project…</p>
    <p v-else-if="isProjectMissing" class="mt-6">This project does not exist.</p>
    <p v-else-if="!project" role="alert" class="mt-6 text-sm text-red-600 dark:text-red-400">
      Could not load the project.
      <button type="button" class="cursor-pointer underline" @click="refetchProject()">Try again</button>
    </p>
    <template v-else>
      <p class="mt-2">
        {{ project.street_address }}, {{ STATE_LABELS[project.state] }} {{ project.zip_code }}
      </p>
      <p v-if="project.status === 'closed'" role="status" class="mt-6 w-fit rounded-md border border-green-600 px-3 py-2 text-sm text-green-700 dark:border-green-500 dark:text-green-400">
        You accepted a quote, so this project is closed.
      </p>

      <p v-if="isPending" class="mt-6">Loading quotes…</p>
      <p v-else-if="isError" role="alert" class="mt-6 text-sm text-red-600 dark:text-red-400">
        Could not load the quotes.
        <button type="button" class="cursor-pointer underline" @click="refetch()">Try again</button>
      </p>
      <p v-else-if="quotes.length === 0" class="mt-6">No installer has sent a quote yet.</p>
      <template v-else>
        <template v-if="quotes.length > 1">
          <label :for="sortId" class="mt-6 block text-sm font-medium text-gray-900 dark:text-gray-100">Sort by</label>
          <select
            :id="sortId"
            v-model="sort"
            class="mt-1 block rounded-md border border-gray-300 bg-white px-3 py-2 text-gray-900 focus-visible:outline-2 focus-visible:outline-purple-600 dark:border-gray-700 dark:bg-gray-900 dark:text-gray-100"
          >
            <option v-for="(label, value) in QUOTE_SORT_LABELS" :key="value" :value="value">{{ label }}</option>
          </select>
        </template>

        <p v-for="message in acceptErrors" :key="message" role="alert" class="mt-6 text-sm text-red-600 dark:text-red-400">
          {{ message }}
        </p>

        <div class="mt-6 w-fit max-w-full overflow-x-auto rounded-md border border-gray-300 dark:border-gray-700">
          <table class="border-separate border-spacing-0 text-sm">
            <thead>
              <tr>
                <td :class="LABEL_CELL"></td>
                <th
                  v-for="quote in quotes"
                  :key="quote.id"
                  scope="col"
                  :class="[QUOTE_CELL, 'font-medium text-gray-900 dark:text-gray-100']"
                >
                  <span class="block">{{ quote.installer.company_name }}</span>
                  <QuoteStatusBadge :status="quote.status" class="mt-1" />
                </th>
              </tr>
            </thead>
            <tbody class="[&>tr:last-child>*]:border-b-0">
              <tr v-for="row in rows" :key="row.label">
                <th scope="row" :class="LABEL_CELL">{{ row.label }}</th>
                <td v-for="quote in quotes" :key="quote.id" :class="QUOTE_CELL">
                  <template v-if="row.isBest?.(quote)">
                    <span class="font-semibold text-green-700 dark:text-green-400">{{ row.value(quote) }}</span>
                    <span class="ml-2 inline-block rounded-full border border-green-600 px-2 py-0.5 text-xs text-green-700 dark:border-green-500 dark:text-green-400">
                      {{ row.bestTag }}
                    </span>
                  </template>
                  <span v-else class="text-gray-900 dark:text-gray-100">{{ row.value(quote) }}</span>
                </td>
              </tr>
              <tr v-if="hasMessages">
                <th scope="row" :class="LABEL_CELL">Message</th>
                <td v-for="quote in quotes" :key="quote.id" :class="[QUOTE_CELL, 'whitespace-pre-line']">
                  {{ quote.message }}
                </td>
              </tr>
              <tr v-if="canAccept">
                <td :class="LABEL_CELL"></td>
                <td v-for="quote in quotes" :key="quote.id" :class="QUOTE_CELL">
                  <template v-if="quote.status === 'pending' && confirmingId === quote.id">
                    <p>Accept this quote? Every other quote is declined, and this cannot be undone.</p>
                    <p class="mt-2 flex flex-wrap gap-x-4 gap-y-2">
                      <button
                        type="button"
                        class="cursor-pointer rounded-md bg-purple-600 px-3 py-1.5 font-medium text-white hover:bg-purple-700 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-purple-600 disabled:cursor-default disabled:opacity-60"
                        :disabled="isAccepting"
                        @click="accept({ body: { quote_id: quote.id, version: quote.version } })"
                      >
                        {{ isAccepting ? 'Accepting…' : 'Yes, accept' }}
                      </button>
                      <button
                        type="button"
                        class="cursor-pointer underline disabled:cursor-default disabled:opacity-60"
                        :disabled="isAccepting"
                        @click="confirmingId = null"
                      >
                        Cancel
                      </button>
                    </p>
                  </template>
                  <button
                    v-else-if="quote.status === 'pending'"
                    type="button"
                    class="cursor-pointer rounded-md bg-purple-600 px-3 py-1.5 font-medium text-white hover:bg-purple-700 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-purple-600"
                    @click="confirmingId = quote.id"
                  >
                    Accept
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </template>
    </template>
  </main>
</template>
