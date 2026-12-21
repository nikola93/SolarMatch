<script setup lang="ts">
defineProps<{
  retrying: boolean
  status: 'loading' | 'ready' | 'error'
}>()

defineEmits<{
  retry: []
}>()
</script>

<template>
  <main
      v-if="status === 'error'"
      class="flex min-h-svh flex-col items-center justify-center px-5 py-8 text-center"
  >
    <h1 class="text-2xl font-semibold text-gray-900 dark:text-gray-100">Can't reach the server</h1>
    <p class="mt-2">The app couldn't start. Check that the server is running, then try again.</p>
    <button
        type="button"
        class="mt-6 cursor-pointer rounded-md bg-purple-600 px-4 py-2 font-medium text-white hover:bg-purple-700 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-purple-600 disabled:cursor-default disabled:opacity-60"
        :disabled="retrying"
        @click="$emit('retry')"
    >
      {{ retrying ? 'Retrying…' : 'Retry' }}
    </button>
  </main>
</template>