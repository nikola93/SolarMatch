import { z } from 'zod'

const email = z.email('Enter a valid email address.')
const password = z.string().min(8, 'Use at least 8 characters.').max(128, 'Use at most 128 characters.')

// The rules depend on the role, so each role has its own shape. The form always holds a company
// name, so the homeowner's shape names it too, without a rule.
export const registerSchema = z.discriminatedUnion('role', [
  z.object({ role: z.literal('homeowner'), email, password, company_name: z.string() }),
  z.object({
    role: z.literal('installer'),
    email,
    password,
    company_name: z.string().trim().min(1, 'Enter your company name.').max(200, 'Use at most 200 characters.'),
  }),
])

export type RegisterValues = z.output<typeof registerSchema>

export const emptyRegister: RegisterValues = { role: 'homeowner', email: '', password: '', company_name: '' }
