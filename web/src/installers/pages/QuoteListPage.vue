<script setup lang="ts">
import { useMutation, useQuery, useQueryClient } from '@tanstack/vue-query'
import { computed, ref } from 'vue'
import {
  installersQuotesListOptions,
  installersQuotesListQueryKey,
  installersQuotesWithdrawMutation,
} from '../../client/@tanstack/vue-query.gen'
import QuoteStatusBadge from '../../components/QuoteStatusBadge.vue'
import { parseApiErrors } from '../../errors/errors.ts'
import { formatDate, formatNumber, formatUsd, formatYears } from '../../utils/format.ts'
import ProjectSummary from '../components/ProjectSummary.vue'

const queryClient = useQueryClient()

const { data, isPending, isError, refetch } = useQuery(installersQuotesListOptions())
const quotes = computed(() => data.value?.quotes ?? [])

// Withdrawing cannot be undone, so the button first asks for a second click.
const confirmingId = ref<number | null>(null)

const {
  mutate: withdraw,
  isPending: isWithdrawing,
  error: withdrawError,
} = useMutation({
  ...installersQuotesWithdrawMutation(),
  // Also after a failure: the quote may have been accepted or declined in the meantime.
  onSettled: async () => {
    await queryClient.invalidateQueries({ queryKey: installersQuotesListQueryKey() })
    confirmingId.value = null
  },
})
const withdrawErrors = computed(() => parseApiErrors(withdrawError.value).form)
</script>

<template>
  <main class="mx-auto w-full max-w-xl px-4 py-10">
    <RouterLink :to="{ name: 'home' }" class="text-sm text-purple-600 underline dark:text-purple-400">
      Back to home
    </RouterLink>
    <h1 class="mt-4 text-2xl font-semibold text-gray-900 dark:text-gray-100">My quotes</h1>

    <p v-for="message in withdrawErrors" :key="message" role="alert" class="mt-6 text-sm text-red-600 dark:text-red-400">
      {{ message }}
    </p>

    <p v-if="isPending" class="mt-6">Loading quotes…</p>
    <p v-else-if="isError" role="alert" class="mt-6 text-sm text-red-600 dark:text-red-400">
      Could not load the quotes.
      <button type="button" class="cursor-pointer underline" @click="refetch()">Try again</button>
    </p>
    <p v-else-if="quotes.length === 0" class="mt-6">
      You have not submitted a quote yet.
      <RouterLink :to="{ name: 'installers-project-list' }" class="text-purple-600 underline dark:text-purple-400">
        Browse open projects
      </RouterLink>
    </p>
    <ul v-else class="mt-6 space-y-3">
      <li v-for="quote in quotes" :key="quote.id" class="rounded-md border border-gray-300 px-4 py-3 dark:border-gray-700">
        <ProjectSummary :project="quote.project">
          <QuoteStatusBadge :status="quote.status" />
        </ProjectSummary>
        <!-- The server sends the address only for an accepted quote. -->
        <p v-if="quote.project_street_address" class="mt-2 text-sm">
          Street address:
          <span class="text-gray-900 dark:text-gray-100">{{ quote.project_street_address }}</span>
        </p>

        <dl class="mt-3 grid grid-cols-2 gap-x-4 gap-y-2 border-t border-gray-300 pt-3 text-sm sm:grid-cols-3 dark:border-gray-700">
          <div>
            <dt>Total price</dt>
            <dd class="text-gray-900 dark:text-gray-100">{{ formatUsd(quote.total_price_usd) }}</dd>
          </div>
          <div>
            <dt>Price per watt</dt>
            <dd class="text-gray-900 dark:text-gray-100">{{ formatUsd(quote.price_per_watt_usd) }}</dd>
          </div>
          <div>
            <dt>System size</dt>
            <dd class="text-gray-900 dark:text-gray-100">{{ quote.system_size_kw }} kW</dd>
          </div>
          <div>
            <dt>Panels</dt>
            <dd class="text-gray-900 dark:text-gray-100">
              {{ formatNumber(quote.panel_count) }} × {{ quote.panel_manufacturer }}
            </dd>
          </div>
          <div>
            <dt>Warranty</dt>
            <dd class="text-gray-900 dark:text-gray-100">{{ formatYears(quote.warranty_years) }}</dd>
          </div>
          <div>
            <dt>Annual production</dt>
            <dd class="text-gray-900 dark:text-gray-100">
              {{ formatNumber(quote.estimated_annual_production_kwh) }} kWh
            </dd>
          </div>
        </dl>
        <p v-if="quote.message" class="mt-3 text-sm whitespace-pre-line">{{ quote.message }}</p>

        <div class="mt-3 flex flex-wrap items-baseline justify-between gap-x-4 gap-y-2 text-sm">
          <time :datetime="quote.created_at">Submitted {{ formatDate(quote.created_at) }}</time>
          <p v-if="quote.status === 'pending' && confirmingId === quote.id" class="flex gap-4">
            Withdraw this quote?
            <button
              type="button"
              class="cursor-pointer text-red-600 underline disabled:cursor-default disabled:opacity-60 dark:text-red-400"
              :disabled="isWithdrawing"
              @click="withdraw({ body: { quote_id: quote.id } })"
            >
              {{ isWithdrawing ? 'Withdrawing…' : 'Yes, withdraw' }}
            </button>
            <button
              type="button"
              class="cursor-pointer underline disabled:cursor-default disabled:opacity-60"
              :disabled="isWithdrawing"
              @click="confirmingId = null"
            >
              Cancel
            </button>
          </p>
          <p v-else-if="quote.status === 'pending'" class="flex gap-4">
            <RouterLink
              :to="{ name: 'installers-quote-update', params: { quoteId: quote.id } }"
              class="text-purple-600 underline dark:text-purple-400"
            >
              Edit
            </RouterLink>
            <button type="button" class="cursor-pointer text-red-600 underline dark:text-red-400" @click="confirmingId = quote.id">
              Withdraw
            </button>
          </p>
        </div>
      </li>
    </ul>
  </main>
</template>
