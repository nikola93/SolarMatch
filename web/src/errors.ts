import type { ErrorResponse } from './client'

export type ApiError = {
  field: string | null
  message: string
}

const UNEXPECTED: ApiError = { field: null, message: 'Something went wrong. Please try again.' }

function isErrorResponse(error: unknown): error is ErrorResponse {
  return typeof error === 'object' && error !== null && 'errors' in error && Array.isArray(error.errors)
}

// Anything that is not the server's error body (network failure, 403, 500) becomes one general error.
export function parseApiErrors(error: unknown): ApiError[] {
  if (error === null || error === undefined) {
    return []
  }
  if (!isErrorResponse(error)) {
    return [UNEXPECTED]
  }
  return error.errors.map(({ loc, msg }) => {
    const field = loc[2]
    return { field: typeof field === 'string' ? field : null, message: msg }
  })
}
