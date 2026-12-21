<script setup lang="ts">
import { useBootstrap } from './bootstrap'
import ItemsPage from './components/ItemsPage.vue'
import ServerDownError from "./components/ServerDownError.vue";

const { status, retrying, retry } = useBootstrap()
</script>

<template>
  <ItemsPage v-if="status === 'ready'" />
  <ServerDownError :retrying="retrying" :status="status" @retry="retry"/>
</template>
