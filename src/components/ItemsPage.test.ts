import { QueryClient, VueQueryPlugin } from '@tanstack/vue-query'
import { flushPromises, mount } from '@vue/test-utils'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import type { ItemResponse } from '../client'
import { itemsList } from '../client'
import ItemsPage from './ItemsPage.vue'

vi.mock('../client/sdk.gen', () => ({ itemsList: vi.fn() }))

function respondWith(items: ItemResponse[]) {
  vi.mocked(itemsList).mockResolvedValue({ data: { items } } as never)
}

function mountPage() {
  return mount(ItemsPage, {
    global: { plugins: [[VueQueryPlugin, { queryClient: new QueryClient() }]] },
  })
}

describe('ItemsPage', () => {
  beforeEach(() => {
    vi.mocked(itemsList).mockReset()
  })

  it('renders the items', async () => {
    respondWith([
      { id: 1, name: 'Banana' },
      { id: 2, name: 'Kesa' },
    ])

    const page = mountPage()
    await flushPromises()

    expect(page.findAll('li').map((item) => item.text())).toEqual(['Banana#1', 'Kesa#2'])
  })

  it('shows the empty state when there are no items', async () => {
    respondWith([])

    const page = mountPage()
    await flushPromises()

    expect(page.text()).toContain('No items yet.')
  })

  it('shows an error when loading fails', async () => {
    vi.mocked(itemsList).mockRejectedValue(new Error('boom'))

    const page = mountPage()
    await flushPromises()

    expect(page.get('[role="alert"]').text()).toContain("Couldn't load items.")
  })

  it('sends the trimmed search text as q', async () => {
    respondWith([])
    const page = mountPage()
    await flushPromises()

    await page.get('input').setValue('  ke ')

    await vi.waitFor(() => {
      expect(itemsList).toHaveBeenLastCalledWith(expect.objectContaining({ body: { q: 'ke' } }))
    })
    await flushPromises()
    expect(page.text()).toContain('No items match "ke".')
  })
})
