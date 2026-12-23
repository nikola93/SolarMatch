import type { ErrorResponse } from './client'

export type ApiErrors = {
  fields: Record<string, string[]>
  form: string[]
}

const UNEXPECTED = 'Something went wrong. Please try again.'

function isErrorResponse(error: unknown): error is ErrorResponse {
  return typeof error === 'object' && error !== null && 'errors' in error && Array.isArray(error.errors)
}

// Anything that is not the server's error body (network failure, 403, 500) becomes one general error.
export function parseApiErrors(error: unknown): ApiErrors {
  const result: ApiErrors = { fields: {}, form: [] }
  if (error === null || error === undefined) {
    return result
  }
  if (!isErrorResponse(error)) {
    result.form.push(UNEXPECTED)
    return result
  }
  for (const { loc, msg } of error.errors) {
    const field = loc[2]
    if (typeof field === 'string') {
      ;(result.fields[field] ??= []).push(msg)
    } else {
      result.form.push(msg)
    }
  }
  return result
}
