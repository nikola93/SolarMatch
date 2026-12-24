import { authCsrf } from '../client'
import { client } from '../client/client.gen.ts'

const CSRF_COOKIE = 'csrftoken'

function readCookie(name: string): string | undefined {
  return document.cookie
    .split('; ')
    .find((row) => row.startsWith(`${name}=`))
    ?.split('=')[1]
}

client.interceptors.request.use((request) => {
  const csrfToken = readCookie(CSRF_COOKIE)
  if (csrfToken) {
    request.headers.set('X-CSRFToken', csrfToken)
  }
  return request
})

export async function initApi(): Promise<void> {
  if (!readCookie(CSRF_COOKIE)) {
    await authCsrf({ throwOnError: true })
  }
}
