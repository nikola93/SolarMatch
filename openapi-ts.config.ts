import { defineConfig } from '@hey-api/openapi-ts'

export default defineConfig({
  input: 'http://localhost:8000/api/openapi.json',
  output: 'src/client',
  plugins: [
    '@hey-api/typescript',
    '@hey-api/sdk',
    // Requests stay relative so they go through the Vite /api proxy.
    { name: '@hey-api/client-fetch', baseUrl: false },
  ],
})
