<script setup lang="ts">
import { useBootstrap } from './bootstrap'
import ServerDownError from "./components/ServerDownError.vue";

const { status, retrying, retry } = useBootstrap()
</script>

<template>
  <RouterView v-if="status === 'ready'" />
  <ServerDownError :retrying="retrying" :status="status" @retry="retry"/>
</template>
