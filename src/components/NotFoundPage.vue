<template>
  <main class="flex min-h-svh flex-col items-center justify-center px-5 py-8 text-center">
    <h1 class="text-2xl font-semibold text-gray-900 dark:text-gray-100">Page not found</h1>
    <p class="mt-2">There's nothing at this address.</p>
    <RouterLink :to="{ name: 'items' }" class="mt-6 text-purple-600 underline dark:text-purple-400">
      Back to items
    </RouterLink>
  </main>
</template>
