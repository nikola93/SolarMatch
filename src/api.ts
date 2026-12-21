export interface Item {
  id: number
  name: string
}

export interface ItemListResponse {
  items: Item[]
}

export interface ItemSearchRequest {
  q: string
}

export interface ErrorResponse {
  errors: Record<string, unknown>[]
}

export class ApiError extends Error {
  readonly status: number
  readonly body: ErrorResponse | null

  constructor(status: number, body: ErrorResponse | null) {
    super(`API request failed with status ${status}`)
    this.status = status
    this.body = body
  }
}

const CSRF_COOKIE = 'csrftoken'

function readCookie(name: string): string | undefined {
  return document.cookie
    .split('; ')
    .find((row) => row.startsWith(`${name}=`))
    ?.split('=')[1]
}

async function rpc<Res>(name: string, body: object = {}, signal?: AbortSignal): Promise<Res> {
  const headers: Record<string, string> = { 'Content-Type': 'application/json' }
  const csrfToken = readCookie(CSRF_COOKIE)
  if (csrfToken) {
    headers['X-CSRFToken'] = csrfToken
  }

  const response = await fetch(`/api/${name}`, {
    method: 'POST',
    headers,
    body: JSON.stringify(body),
    signal,
  })

  if (!response.ok) {
    const errorBody = response.headers.get('Content-Type')?.includes('application/json')
      ? ((await response.json()) as ErrorResponse)
      : null
    throw new ApiError(response.status, errorBody)
  }
  return (await response.json()) as Res
}

export async function initApi(): Promise<void> {
  if (!readCookie(CSRF_COOKIE)) {
    await rpc('auth.csrf')
  }
}

export const api = {
  itemsList: (signal?: AbortSignal) => rpc<ItemListResponse>('items.list', {}, signal),
  itemsSearch: (request: ItemSearchRequest, signal?: AbortSignal) =>
    rpc<ItemListResponse>('items.search', request, signal),
}
