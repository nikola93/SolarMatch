import { defineConfig } from '@hey-api/openapi-ts'

// Every RPC is a POST, so read-only ones are recognised by name to get query helpers.
const READ_ONLY_RPC = /\/(get|list|search|count)$/

export default defineConfig({
  input: 'http://localhost:8000/api/openapi.json',
  output: 'src/client',
  parser: {
    hooks: {
      operations: {
        getKind: (operation) => (READ_ONLY_RPC.test(operation.path) ? ['query'] : undefined),
      },
    },
  },
  plugins: [
    '@hey-api/typescript',
    '@hey-api/sdk',
    '@tanstack/vue-query',
    // Requests stay relative so they go through the Vite /api proxy.
    { name: '@hey-api/client-fetch', baseUrl: false },
  ],
})
