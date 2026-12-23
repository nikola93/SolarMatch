<script setup lang="ts">
import { useBootstrap } from './bootstrap'
import ServerDownError from "./pages/errors/ServerDownError.vue";

const { status, retrying, retry } = useBootstrap()
</script>

<template>
  <RouterView v-if="status === 'ready'" />
  <ServerDownError v-else-if="status === 'error'" :retrying="retrying" @retry="retry" />
</template>
