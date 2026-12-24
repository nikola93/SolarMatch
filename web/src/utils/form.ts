import type { AnyFormApi } from '@tanstack/vue-form'
import { parseApiErrors } from '../errors/errors.ts'

// A schema reports an issue object, the server a plain message.
export function errorMessages(errors: unknown[]): string[] {
  return errors.flatMap((error) => {
    if (typeof error === 'string') {
      return [error]
    }
    if (typeof error === 'object' && error !== null && 'message' in error && typeof error.message === 'string') {
      return [error.message]
    }
    return []
  })
}

// Puts the server's field errors under the fields. They disappear with the next edit.
export function showServerErrors(form: AnyFormApi, error: unknown): void {
  form.setErrorMap({ onServer: { fields: parseApiErrors(error).fields } })
}
