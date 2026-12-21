<script setup lang="ts">
import { keepPreviousData, useQuery } from '@tanstack/vue-query'
import { computed, ref } from 'vue'
import { api } from '../api'
import { refDebounced } from "@vueuse/core";

const query = ref('')
const debouncedQuery = refDebounced(query, 150)
const search = computed(() => debouncedQuery.value.trim())

const {
  data,
  isFetching: loading,
  isError: failed,
  refetch,
} = useQuery({
  queryKey: ['items', search],
  queryFn: ({ signal }) =>
    search.value ? api.itemsSearch({ q: search.value }, signal) : api.itemsList(signal),
  placeholderData: keepPreviousData,
  retry: false,
})

const items = computed(() => data.value?.items ?? [])
</script>

<template>
  <main class="mx-auto w-full max-w-xl px-4 py-10">
    <h1 class="text-2xl font-semibold text-gray-900 dark:text-gray-100">Items</h1>

    <input
      v-model="query"
      type="search"
      placeholder="Search by name"
      aria-label="Search items"
      class="mt-6 w-full rounded-md border border-gray-300 bg-white px-3 py-2 text-gray-900 placeholder:text-gray-400 focus:border-purple-500 focus:ring-2 focus:ring-purple-200 focus:outline-none dark:border-gray-700 dark:bg-gray-900 dark:text-gray-100 dark:focus:ring-purple-900"
    />

    <p v-if="failed" role="alert" class="mt-6 text-red-600 dark:text-red-400">
      Couldn't load items.
      <button type="button" class="cursor-pointer underline" @click="refetch()">Try again</button>
    </p>
    <p v-else-if="loading && items.length === 0" class="mt-6">Loading…</p>
    <p v-else-if="items.length === 0" class="mt-6">
      {{ search ? `No items match "${search}".` : 'No items yet.' }}
    </p>
    <ul
      v-else
      class="mt-6 divide-y divide-gray-200 rounded-md border border-gray-200 transition-opacity dark:divide-gray-800 dark:border-gray-800"
      :class="{ 'opacity-60': loading }"
    >
      <li v-for="item in items" :key="item.id" class="flex items-center justify-between px-4 py-3">
        <span class="text-gray-900 dark:text-gray-100">{{ item.name }}</span>
        <span class="text-sm text-gray-400 dark:text-gray-500">#{{ item.id }}</span>
      </li>
    </ul>
  </main>
</template>
