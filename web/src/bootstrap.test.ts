import { flushPromises } from '@vue/test-utils'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { initApi } from './api'
import { useBootstrap } from './bootstrap'

vi.mock('./api', () => ({ initApi: vi.fn() }))
vi.mock('./session', () => ({ loadCurrentUser: vi.fn() }))

describe('useBootstrap', () => {
  beforeEach(() => {
    vi.mocked(initApi).mockReset()
    vi.spyOn(console, 'error').mockImplementation(() => {})
  })

  it('is loading until the API is initialised, then ready', async () => {
    vi.mocked(initApi).mockResolvedValue()

    const { status } = useBootstrap()
    expect(status.value).toBe('loading')

    await flushPromises()
    expect(status.value).toBe('ready')
  })

  it('reports an error when initialisation fails', async () => {
    vi.mocked(initApi).mockRejectedValue(new Error('server down'))

    const { status } = useBootstrap()
    await flushPromises()

    expect(status.value).toBe('error')
  })

  it('recovers on retry', async () => {
    vi.mocked(initApi).mockRejectedValueOnce(new Error('server down')).mockResolvedValue()
    const { status, retrying, retry } = useBootstrap()
    await flushPromises()

    const retried = retry()
    expect(retrying.value).toBe(true)
    await retried

    expect(status.value).toBe('ready')
    expect(retrying.value).toBe(false)
  })
})
